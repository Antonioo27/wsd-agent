"""Simplified and Extended Lesk (course slides on WSD; docs/DECISIONS.md, D-011, D-012).

Simplified Lesk. For each candidate sense s of the target word:
    signature(s) = words of the definition and examples of s
    context      = content words of the sentence, without the target word
    overlap(s)   = |signature(s) ∩ context|   (distinct words in common)
and the answer is
    s^ = argmax_s overlap(s)
Ties, including the case where every overlap is 0, go to the sense that comes
first in WordNet's order, so with no overlap at all the answer is the WordNet
first sense.

Extended Lesk differs in three ways:
- the signature also contains the definitions and examples of the hypernyms
  (more general meanings) and hyponyms (more specific meanings) of s;
- the score can weight each shared word w by its rarity, instead of 1:
      score(s) = sum over w in overlap(s) of idf(w),  idf(w) = log(N / df(w))
  with N = number of WordNet synsets and df(w) = number of synset glosses
  containing w (the "Corpus Lesk" weighting of the slides, -log P(w));
- with no overlap at all it gives no answer (unless there is a single
  candidate), like the extended Lesk of Raganato et al. (2017).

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

import math
import re
from collections import Counter
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from functools import lru_cache

from nltk.corpus import stopwords as nltk_stopwords
from nltk.corpus.reader.wordnet import Synset, WordNetCorpusReader

from wsd_agent.corpus import Instance
from wsd_agent.wordnet import DEFAULT_DATA_DIR, Candidate, candidates, use_nltk_data

CONTENT_POS = frozenset({"NOUN", "VERB", "ADJ", "ADV"})
_WORD = re.compile(r"[a-z]+")


@lru_cache(maxsize=None)
def load_stopwords(data_dir: str = str(DEFAULT_DATA_DIR)) -> frozenset[str]:
    """NLTK's English stopword list (198 words), read from data_dir."""
    use_nltk_data(data_dir)
    return frozenset(nltk_stopwords.words("english"))


def _gloss(synset: Synset) -> str:
    """Definition and examples of a synset, as one text."""
    return " ".join([synset.definition(), *synset.examples()])


@dataclass(frozen=True)
class LeskScore:
    candidate: Candidate
    overlap: frozenset[str]  # words shared by signature and context
    score: float  # number of shared words, or the sum of their idf weights


class SimplifiedLesk:
    # With no overlap at all, answer with the WordNet first sense.
    fallback_to_first_sense = True

    def __init__(self, wordnet: WordNetCorpusReader, stopwords: frozenset[str]):
        self._wordnet = wordnet
        self._stopwords = stopwords
        self._forms_cache: dict[str, frozenset[str]] = {}
        self._signature_cache: dict[str, frozenset[str]] = {}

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

    def words(self, text: str) -> frozenset[str]:
        """Lemmas of a definition or example text, without stopwords."""
        words = set()
        for word in _WORD.findall(text.lower()):
            if word not in self._stopwords:
                words |= self._forms(word)
        return frozenset(words - self._stopwords)

    def signature_synsets(self, candidate: Candidate) -> list[Synset]:
        """Synsets whose definitions and examples form the signature."""
        return [self._wordnet.synset(candidate.synset)]

    def signature(self, candidate: Candidate) -> frozenset[str]:
        if candidate.synset not in self._signature_cache:
            words = set()
            for synset in self.signature_synsets(candidate):
                words |= self.words(_gloss(synset))
            self._signature_cache[candidate.synset] = frozenset(words)
        return self._signature_cache[candidate.synset]

    def context(self, instance: Instance) -> frozenset[str]:
        return frozenset(
            token.lemma
            for index, token in enumerate(instance.sentence.tokens)
            if index != instance.index
            and token.pos in CONTENT_POS
            and token.lemma not in self._stopwords
        )

    def _score(self, overlap: frozenset[str]) -> float:
        return len(overlap)

    def scores(self, instance: Instance) -> list[LeskScore]:
        """Overlap and score of every candidate, in WordNet's sense order."""
        context = self.context(instance) - {instance.lemma}
        result = []
        for c in candidates(self._wordnet, instance.lemma, instance.pos):
            overlap = (self.signature(c) - {instance.lemma}) & context
            result.append(LeskScore(c, overlap, self._score(overlap)))
        return result

    def sense_for(self, instance: Instance) -> str | None:
        scores = self.scores(instance)
        if not scores:
            return None
        # max() keeps the first maximum: ties go to the earlier WordNet sense.
        best = max(scores, key=lambda s: s.score)
        if best.score == 0 and len(scores) > 1 and not self.fallback_to_first_sense:
            return None
        return best.candidate.key

    def predict(self, instances: Iterable[Instance]) -> dict[str, str]:
        predictions = {}
        for instance in instances:
            sense = self.sense_for(instance)
            if sense is not None:
                predictions[instance.id] = sense
        return predictions


class ExtendedLesk(SimplifiedLesk):
    """Signature extended with hypernyms and hyponyms; no answer without overlap.

    idf: weights for the shared words (see gloss_idf); None counts each word 1.
    """

    fallback_to_first_sense = False

    def __init__(
        self,
        wordnet: WordNetCorpusReader,
        stopwords: frozenset[str],
        idf: Mapping[str, float] | None = None,
    ):
        super().__init__(wordnet, stopwords)
        self._idf = idf

    def signature_synsets(self, candidate: Candidate) -> list[Synset]:
        synset = self._wordnet.synset(candidate.synset)
        return [
            synset,
            *synset.hypernyms(),
            *synset.instance_hypernyms(),
            *synset.hyponyms(),
            *synset.instance_hyponyms(),
        ]

    def _score(self, overlap: frozenset[str]) -> float:
        if self._idf is None:
            return len(overlap)
        # Signature words come from WordNet glosses, so they all have a weight.
        return sum(self._idf[word] for word in overlap)


def gloss_idf(wordnet: WordNetCorpusReader, stopwords: frozenset[str]) -> dict[str, float]:
    """idf(w) = log(N / df(w)) over the glosses of all WordNet synsets.

    N is the number of synsets (117,659 in WordNet 3.0); df(w) is the number of
    synsets whose definition or examples contain w, after the same processing
    as the signatures (lemmas, no stopwords). Rare words get high weights.
    """
    reader = SimplifiedLesk(wordnet, stopwords)
    document_frequency: Counter[str] = Counter()
    n_synsets = 0
    for synset in wordnet.all_synsets():
        n_synsets += 1
        document_frequency.update(reader.words(_gloss(synset)))
    return {
        word: math.log(n_synsets / count) for word, count in document_frequency.items()
    }
