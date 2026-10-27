"""Supervised Naive Bayes WSD trained on SemCor (course slides; docs/DECISIONS.md, D-014).

For a target word w with candidate senses s and context features f_1 .. f_n:

    s^ = argmax_s  P(s) * prod_j P(f_j | s)

computed with logarithms (a product of many small probabilities underflows):

    score(s) = log P(s) + sum_j log P(f_j | s)
    P(s)       = count(s, w) / count(w)
    P(f_j | s) = (count(f_j, s) + 1) / (count(s) + |V|)

- count(s, w): SemCor instances of w annotated with s; count(w): all of them;
- count(f_j, s): how many of those sentences contain the word f_j;
- count(s): total number of context words seen with s;
- |V|: number of distinct context words seen with any sense of w;
- the +1 is add-one smoothing: an unseen pair (f_j, s) does not zero the product.

Without context words the score is log P(s): Naive Bayes is the MFS plus the
context. Words never seen with any sense of w in SemCor are ignored. They
cannot tell the senses apart, but with add-one smoothing each of them would
favour the senses with few examples (smaller denominator): on the dev set
keeping them gives F1 38.5, ignoring them 57.8.

Other rules follow SemCorMFS (baselines.py), so that the difference between
the two measures the contribution of the context only:
- every sense key of a SemCor line is counted;
- (lemma, PoS) never seen in SemCor: its only candidate if it has one,
  otherwise no answer;
- senses never seen in SemCor have P(s) = 0 and are never chosen;
- ties go to the earlier WordNet sense.

Features: lemmas of the NOUN, VERB, ADJ, ADV tokens of the sentence, minus
NLTK's stopwords and the target word, each counted once (the context of
Simplified Lesk).
"""

import math
from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass

from nltk.corpus.reader.wordnet import WordNetCorpusReader

from wsd_agent.corpus import Corpus, Instance
from wsd_agent.gold import GoldKeys
from wsd_agent.lesk import CONTENT_POS
from wsd_agent.wordnet import Candidate, candidates


@dataclass(frozen=True)
class NaiveBayesScore:
    candidate: Candidate
    log_prior: float  # log P(s)
    log_likelihood: float  # sum_j log P(f_j | s)
    used_features: frozenset[str]  # context words seen with w in SemCor

    @property
    def score(self) -> float:
        return self.log_prior + self.log_likelihood


class NaiveBayesWSD:
    def __init__(
        self,
        semcor: Corpus,
        semcor_gold: GoldKeys,
        wordnet: WordNetCorpusReader,
        stopwords: frozenset[str],
    ):
        self._wordnet = wordnet
        self._stopwords = stopwords
        # (lemma, pos) -> sense key -> count(s, w)
        self._sense_counts: dict[tuple[str, str], Counter[str]] = {}
        # (lemma, pos) -> sense key -> feature -> count(f, s)
        self._feature_counts: dict[tuple[str, str], dict[str, Counter[str]]] = {}
        for instance in semcor.instances():
            pair = (instance.lemma, instance.pos)
            features = self.features(instance)
            senses = self._sense_counts.setdefault(pair, Counter())
            by_sense = self._feature_counts.setdefault(pair, {})
            for key in semcor_gold[instance.id]:
                senses[key] += 1
                by_sense.setdefault(key, Counter()).update(features)
        # |V| and count(s) do not depend on the test instance: compute them once.
        self._vocabulary = {
            pair: frozenset().union(*by_sense.values())
            for pair, by_sense in self._feature_counts.items()
        }
        self._feature_totals = {
            pair: {key: sum(c.values()) for key, c in by_sense.items()}
            for pair, by_sense in self._feature_counts.items()
        }

    def features(self, instance: Instance) -> frozenset[str]:
        return frozenset(
            token.lemma
            for index, token in enumerate(instance.sentence.tokens)
            if index != instance.index
            and token.pos in CONTENT_POS
            and token.lemma not in self._stopwords
            and token.lemma != instance.lemma
        )

    def scores(self, instance: Instance) -> list[NaiveBayesScore]:
        """Scores of the candidates seen in SemCor, in WordNet's sense order."""
        pair = (instance.lemma, instance.pos)
        if pair not in self._sense_counts:
            return []
        sense_counts = self._sense_counts[pair]
        vocabulary = self._vocabulary[pair]
        total = sum(sense_counts.values())
        used = self.features(instance) & vocabulary
        result = []
        for candidate in candidates(self._wordnet, *pair):
            count = sense_counts[candidate.key]
            if count == 0:
                continue
            feature_counts = self._feature_counts[pair][candidate.key]
            denominator = self._feature_totals[pair][candidate.key] + len(vocabulary)
            log_likelihood = sum(
                math.log((feature_counts[f] + 1) / denominator) for f in used
            )
            result.append(
                NaiveBayesScore(candidate, math.log(count / total), log_likelihood, used)
            )
        return result

    def sense_for(self, instance: Instance) -> str | None:
        scores = self.scores(instance)
        if scores:
            # max() keeps the first maximum: ties go to the earlier WordNet sense.
            return max(scores, key=lambda s: s.score).candidate.key
        if (instance.lemma, instance.pos) in self._sense_counts:
            return None
        senses = candidates(self._wordnet, instance.lemma, instance.pos)
        return senses[0].key if len(senses) == 1 else None

    def predict(self, instances: Iterable[Instance]) -> dict[str, str]:
        predictions = {}
        for instance in instances:
            sense = self.sense_for(instance)
            if sense is not None:
                predictions[instance.id] = sense
        return predictions
