"""Simplified Lesk (course slides on WSD; docs/DECISIONS.md, D-011).

For each candidate sense s of the target word:
    signature(s) = words of the definition and examples of s
    context      = content words of the sentence, without the target word
    overlap(s)   = |signature(s) ∩ context|   (distinct words in common)
and the answer is
    s^ = argmax_s overlap(s)
Ties, including the case where every overlap is 0, go to the sense that comes
first in WordNet's order, so with no overlap at all the answer is the WordNet
first sense.

Words are compared as lemmas:
- context: the lemmas given by the dataset, only for NOUN, VERB, ADJ, ADV
  tokens, minus NLTK's English stopwords (they remove "be", "have", ...);
- signature: definition and example words, lowercased, minus stopwords; each
  word is replaced by all its WordNet base forms plus itself, because without
  the part of speech morphy() can pick the wrong one ("was" -> "wa" as a noun,
  "costs" stays "costs").
The target lemma is removed from the signatures: examples often contain the
target word itself ("The team reported ..."), which would add one point to
every such sense without telling them apart.
"""

import re
from collections.abc import Iterable
from dataclasses import dataclass
from functools import lru_cache

from nltk.corpus import stopwords as nltk_stopwords
from nltk.corpus.reader.wordnet import WordNetCorpusReader

from wsd_agent.corpus import Instance
from wsd_agent.wordnet import DEFAULT_DATA_DIR, Candidate, candidates, use_nltk_data

CONTENT_POS = frozenset({"NOUN", "VERB", "ADJ", "ADV"})
_WORD = re.compile(r"[a-z]+")


@lru_cache(maxsize=None)
def load_stopwords(data_dir: str = str(DEFAULT_DATA_DIR)) -> frozenset[str]:
    """NLTK's English stopword list (198 words), read from data_dir."""
    use_nltk_data(data_dir)
    return frozenset(nltk_stopwords.words("english"))


@dataclass(frozen=True)
class LeskScore:
    candidate: Candidate
    overlap: frozenset[str]  # words shared by signature and context


class SimplifiedLesk:
    def __init__(self, wordnet: WordNetCorpusReader, stopwords: frozenset[str]):
        self._wordnet = wordnet
        self._stopwords = stopwords
        self._forms_cache: dict[str, frozenset[str]] = {}

    def _forms(self, word: str) -> frozenset[str]:
        """The word itself plus its base forms as noun, verb, adjective, adverb."""
        if word not in self._forms_cache:
            forms = {word}
            for wn_pos in ("n", "v", "a", "r"):
                base = self._wordnet.morphy(word, wn_pos)
                if base is not None:
                    forms.add(base)
            self._forms_cache[word] = frozenset(forms)
        return self._forms_cache[word]

    def signature(self, candidate: Candidate) -> frozenset[str]:
        text = " ".join([candidate.definition, *candidate.examples]).lower()
        signature = set()
        for word in _WORD.findall(text):
            if word not in self._stopwords:
                signature |= self._forms(word)
        return frozenset(signature - self._stopwords)

    def context(self, instance: Instance) -> frozenset[str]:
        return frozenset(
            token.lemma
            for index, token in enumerate(instance.sentence.tokens)
            if index != instance.index
            and token.pos in CONTENT_POS
            and token.lemma not in self._stopwords
        )

    def scores(self, instance: Instance) -> list[LeskScore]:
        """Overlap of every candidate, in WordNet's sense order."""
        context = self.context(instance) - {instance.lemma}
        return [
            LeskScore(c, (self.signature(c) - {instance.lemma}) & context)
            for c in candidates(self._wordnet, instance.lemma, instance.pos)
        ]

    def sense_for(self, instance: Instance) -> str | None:
        scores = self.scores(instance)
        if not scores:
            return None
        # max() keeps the first maximum: ties go to the earlier WordNet sense.
        return max(scores, key=lambda s: len(s.overlap)).candidate.key

    def predict(self, instances: Iterable[Instance]) -> dict[str, str]:
        predictions = {}
        for instance in instances:
            sense = self.sense_for(instance)
            if sense is not None:
                predictions[instance.id] = sense
        return predictions
