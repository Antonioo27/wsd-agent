"""Tools of the WSD agent (docs/DECISIONS.md, D-017).

Two layers:
- WSDTools: plain methods that return data about the candidate senses of one
  instance, built on the Phase 2 baselines. No LLM and no LangGraph: they are
  tested with pytest and can be called directly by a pipeline;
- langchain_tools(): thin LangChain @tool wrappers returning compact text
  (one line per sense, numbered as in the prompt) for the LLM to read. Short
  outputs matter: the free API allows 16K tokens/min. The instance comes from
  the graph state (InjectedState): the LLM sees only the sense argument.

Tools:
- sense_frequency: how often SemCor annotates the word with each sense (MFS);
- lesk_overlap: words shared by the sentence and each definition (Simplified Lesk);
- lesk_emb_scores: Basile et al. (2014), 0.5 cosine(gloss, document) + 0.5 p(s|w);
- semcor_examples: sentences of SemCor annotated with a sense (its real usage);
- related_senses: synonyms, hypernyms and hyponyms of one sense (WordNet).
"""

from collections.abc import Iterable
from contextlib import AbstractContextManager, nullcontext
from dataclasses import dataclass
from typing import Annotated

from langchain_core.tools import BaseTool, tool
from langgraph.prebuilt import InjectedState
from nltk.corpus.reader.wordnet import WordNetCorpusReader

from wsd_agent.baselines import SemCorMFS
from wsd_agent.corpus import Corpus, Instance
from wsd_agent.gold import GoldKeys
from wsd_agent.lesk import SimplifiedLesk
from wsd_agent.lesk_emb import LeskEmb, TermVectors
from wsd_agent.wordnet import Candidate, candidates

MAX_EXAMPLE_WORDS = 40  # longer SemCor sentences are cut around the target word
MAX_HYPONYMS = 5


@dataclass(frozen=True)
class SenseFrequency:
    sense_number: int
    count: int  # times SemCor annotates (lemma, PoS) with this sense


@dataclass(frozen=True)
class SenseOverlap:
    sense_number: int
    words: tuple[str, ...]  # sorted words shared by sentence and definition + examples


@dataclass(frozen=True)
class SenseEmbScore:
    sense_number: int
    score: float  # 0.5 similarity + 0.5 probability
    similarity: float  # cosine between extended gloss and document
    probability: float  # p(s | w) from WordNet's sense counts, add-one smoothed


@dataclass(frozen=True)
class RelatedSenses:
    sense_number: int
    synonyms: tuple[str, ...]  # other words of the synset
    hypernyms: tuple[tuple[str, str], ...]  # (words, definition) of each more general synset
    hyponyms: tuple[str, ...]  # first word of up to MAX_HYPONYMS more specific synsets


class WSDTools:
    """The data behind the tools, for the instances of one evaluation corpus."""

    def __init__(
        self,
        wordnet: WordNetCorpusReader,
        corpus: Corpus,
        semcor: Corpus,
        semcor_gold: GoldKeys,
        stopwords: frozenset[str],
        vectors: TermVectors,
    ):
        self._wordnet = wordnet
        self._mfs = SemCorMFS(semcor, semcor_gold)
        self._lesk = SimplifiedLesk(wordnet, stopwords)
        self._lesk_emb = LeskEmb(wordnet, vectors)
        # Lesk+emb uses the whole document as context (D-013); v3 prompt also uses
        # the immediately adjacent sentences of the same document.
        self._document_bags = {}
        self._neighbors: dict[str, tuple[str | None, str | None]] = {}
        for document in corpus.documents:
            bag = self._lesk_emb.document_context(document)
            sents = document.sentences
            for idx, sentence in enumerate(sents):
                self._document_bags[sentence.id] = bag
                prev_text = sents[idx - 1].text if idx > 0 else None
                next_text = sents[idx + 1].text if idx + 1 < len(sents) else None
                self._neighbors[sentence.id] = (prev_text, next_text)
        # Sense key -> SemCor instances annotated with it, in corpus order.
        self._examples: dict[str, list[Instance]] = {}
        for instance in semcor.instances():
            for key in semcor_gold[instance.id]:
                self._examples.setdefault(key, []).append(instance)

    def senses(self, instance: Instance) -> list[Candidate]:
        return candidates(self._wordnet, instance.lemma, instance.pos)

    def sense_frequency(self, instance: Instance) -> list[SenseFrequency]:
        return [
            SenseFrequency(c.sense_number, self._mfs.sense_count(instance.lemma, instance.pos, c.key))
            for c in self.senses(instance)
        ]

    def lesk_overlap(self, instance: Instance) -> list[SenseOverlap]:
        return [
            SenseOverlap(s.candidate.sense_number, tuple(sorted(s.overlap)))
            for s in self._lesk.scores(instance)
        ]

    def lesk_emb_scores(self, instance: Instance) -> list[SenseEmbScore]:
        bag = self._document_bags[instance.sentence.id]
        return [
            SenseEmbScore(s.candidate.sense_number, s.score, s.similarity, s.probability)
            for s in self._lesk_emb.scores(instance, bag)
        ]

    def surrounding_sentences(self, instance: Instance) -> tuple[str | None, str | None]:
        """Previous and next sentences in the same document, or None at boundaries."""
        return self._neighbors.get(instance.sentence.id, (None, None))

    def semcor_examples(self, instance: Instance, sense_number: int, limit: int = 2) -> list[str]:
        """Up to limit SemCor sentences with this sense, target word in [brackets]."""
        candidate = self._candidate(instance, sense_number)
        return [_mark(example) for example in self._examples.get(candidate.key, [])[:limit]]

    def related_senses(self, instance: Instance, sense_number: int) -> RelatedSenses:
        candidate = self._candidate(instance, sense_number)
        synset = self._wordnet.synset(candidate.synset)
        # NLTK keeps the pointers of a synset in a set, whose order changes with
        # every Python process (hash randomization): sort them, or the prompt
        # (and its cache key) would change from run to run.
        by_name = lambda s: s.name()  # noqa: E731
        hypernyms = sorted(synset.hypernyms() + synset.instance_hypernyms(), key=by_name)
        hyponyms = sorted(synset.hyponyms() + synset.instance_hyponyms(), key=by_name)
        return RelatedSenses(
            sense_number,
            tuple(_words(n) for n in candidate.lemma_names if n.lower() != instance.lemma),
            tuple((", ".join(map(_words, h.lemma_names())), h.definition()) for h in hypernyms),
            tuple(_words(h.lemma_names()[0]) for h in hyponyms[:MAX_HYPONYMS]),
        )

    def _candidate(self, instance: Instance, sense_number: int) -> Candidate:
        senses = self.senses(instance)
        if not 1 <= sense_number <= len(senses):
            raise ValueError(f"sense {sense_number} does not exist: the senses are 1-{len(senses)}")
        return senses[sense_number - 1]


def _words(lemma_name: str) -> str:
    return lemma_name.replace("_", " ")


def _mark(instance: Instance) -> str:
    """The sentence with the target in [brackets], cut to MAX_EXAMPLE_WORDS around it."""
    tokens = [t.text for t in instance.sentence.tokens]
    tokens[instance.index] = f"[{tokens[instance.index]}]"
    start = max(0, min(instance.index - MAX_EXAMPLE_WORDS // 2, len(tokens) - MAX_EXAMPLE_WORDS))
    end = start + MAX_EXAMPLE_WORDS
    text = " ".join(tokens[start:end])
    return ("... " if start > 0 else "") + text + (" ..." if end < len(tokens) else "")


# Text formats read by the LLM: one line per sense, numbered as in the prompt.

def format_frequency(rows: Iterable[SenseFrequency]) -> str:
    rows = list(rows)
    total = sum(r.count for r in rows)
    if total == 0:
        return "The word never occurs with these senses in SemCor."
    lines = [f"Annotated occurrences in SemCor ({total} in total):"]
    lines += [f"{r.sense_number}: {r.count}" for r in rows]
    return "\n".join(lines)


def format_overlap(rows: Iterable[SenseOverlap]) -> str:
    lines = ["Words shared by the sentence and the definition/examples of each sense:"]
    lines += [f"{r.sense_number}: {', '.join(r.words) if r.words else '-'}" for r in rows]
    return "\n".join(lines)


def format_emb_scores(rows: Iterable[SenseEmbScore]) -> str:
    lines = ["Score = 0.5 similarity(gloss, document) + 0.5 frequency; higher is better:"]
    lines += [
        f"{r.sense_number}: {r.score:.3f} (similarity {r.similarity:.3f}, frequency {r.probability:.3f})"
        for r in rows
    ]
    return "\n".join(lines)


def format_emb_similarity(rows: Iterable[SenseEmbScore]) -> str:
    """Cosine similarity only (without WordNet/SemCor frequency), for v3."""
    lines = ["Semantic similarity between each sense's extended definition and the document (higher is better):"]
    lines += [f"{r.sense_number}: {r.similarity:.3f}" for r in rows]
    return "\n".join(lines)


def format_examples(sense_number: int, examples: list[str]) -> str:
    if not examples:
        return f"No SemCor sentence is annotated with sense {sense_number}."
    return "\n".join([f"SemCor sentences with sense {sense_number}:"] + [f"- {e}" for e in examples])


def format_related(related: RelatedSenses) -> str:
    lines = [f"Sense {related.sense_number}:"]
    lines.append(f"synonyms: {', '.join(related.synonyms) if related.synonyms else '-'}")
    for words, definition in related.hypernyms:
        lines.append(f"more general: {words} ({definition})")
    if not related.hypernyms:
        lines.append("more general: -")
    lines.append(f"more specific: {', '.join(related.hyponyms) if related.hyponyms else '-'}")
    return "\n".join(lines)


def langchain_tools(
    tools: WSDTools, lock: AbstractContextManager | None = None, similarity_only: bool = False
) -> list[BaseTool]:
    """The tools as LangChain tools, for a graph whose state has an "instance".

    lock guards WordNet: NLTK's reader is not thread-safe, and a ToolNode runs
    the calls of one turn, and the graph runs of different instances, in threads.
    When similarity_only is True (v3), lesk_emb_scores is replaced by
    lesk_emb_similarity so frequency does not leak into the similarity signal.
    """
    lock = lock or nullcontext()

    @tool
    def sense_frequency(instance: Annotated[Instance, InjectedState("instance")]) -> str:
        """How many times each sense of the target word is annotated in SemCor, a sense-annotated corpus."""
        with lock:
            return format_frequency(tools.sense_frequency(instance))

    @tool
    def lesk_overlap(instance: Annotated[Instance, InjectedState("instance")]) -> str:
        """Words that the sentence shares with the definition and examples of each sense (Lesk algorithm)."""
        with lock:
            return format_overlap(tools.lesk_overlap(instance))

    @tool
    def lesk_emb_scores(instance: Annotated[Instance, InjectedState("instance")]) -> str:
        """Semantic similarity between the document and each sense's gloss, combined with sense frequency."""
        with lock:
            return format_emb_scores(tools.lesk_emb_scores(instance))

    @tool
    def lesk_emb_similarity(instance: Annotated[Instance, InjectedState("instance")]) -> str:
        """Semantic similarity between the document and each sense's extended definition (cosine only)."""
        with lock:
            return format_emb_similarity(tools.lesk_emb_scores(instance))

    @tool(parse_docstring=True)
    def semcor_examples(sense: int, instance: Annotated[Instance, InjectedState("instance")]) -> str:
        """Example sentences from SemCor where the target word has the given sense.

        Args:
            sense: the sense number, as in the list of senses.
        """
        try:
            with lock:
                return format_examples(sense, tools.semcor_examples(instance, sense))
        except ValueError as e:
            return str(e)

    @tool(parse_docstring=True)
    def related_senses(sense: int, instance: Annotated[Instance, InjectedState("instance")]) -> str:
        """Synonyms, more general and more specific concepts of one sense (WordNet).

        Args:
            sense: the sense number, as in the list of senses.
        """
        try:
            with lock:
                return format_related(tools.related_senses(instance, sense))
        except ValueError as e:
            return str(e)

    emb_tool = lesk_emb_similarity if similarity_only else lesk_emb_scores
    return [sense_frequency, lesk_overlap, emb_tool, semcor_examples, related_senses]
