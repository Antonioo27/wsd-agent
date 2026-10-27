"""Most-frequent-sense baselines.

- WordNet first sense: the first candidate in WordNet's sense order.
- MFS on SemCor: the sense of the lemma seen most often in SemCor. It is the
  Naive Bayes classifier of the course with the prior only:
      s^ = argmax_s P(s),  P(s) = count(s, w) / count(w)
  where w is the (lemma, PoS) and count(s, w) how many times SemCor annotates
  w with sense s. count(w) is the same for every s, so the argmax is the sense
  with the highest count.

SemCorMFS reproduces the MFS system of Raganato et al. (2017) exactly: its
answers are identical to Output_Systems_ALL/MFS_semcor.key (docs/DECISIONS.md,
D-010).
"""

from collections.abc import Iterable

from nltk.corpus.reader.wordnet import WordNetCorpusReader

from wsd_agent.corpus import Corpus, Instance
from wsd_agent.gold import GoldKeys
from wsd_agent.wordnet import candidates


def wn_first_sense(
    instances: Iterable[Instance], wordnet: WordNetCorpusReader
) -> dict[str, str]:
    """Answer every instance with its first WordNet candidate."""
    predictions = {}
    for instance in instances:
        senses = candidates(wordnet, instance.lemma, instance.pos)
        if senses:
            predictions[instance.id] = senses[0].key
    return predictions


class SemCorMFS:
    """Most frequent sense counted on SemCor, as in Raganato et al. (2017).

    - Lemma seen in SemCor: the sense with the highest count. Every sense key
      of a gold line is counted. Ties go to the sense listed first by a
      Python 2.7 dict holding the counts (see _Python2DictOrder).
    - Lemma not seen, with a single candidate: that candidate.
    - Lemma not seen, with several candidates: no answer.
    """

    def __init__(self, semcor: Corpus, semcor_gold: GoldKeys):
        self._counts: dict[tuple[str, str], dict[str, int]] = {}
        self._order: dict[tuple[str, str], _Python2DictOrder] = {}
        for instance in semcor.instances():
            pair = (instance.lemma, instance.pos)
            counts = self._counts.setdefault(pair, {})
            order = self._order.setdefault(pair, _Python2DictOrder())
            for key in semcor_gold[instance.id]:
                counts[key] = counts.get(key, 0) + 1
                order.add(key)

    def sense_count(self, lemma: str, pos: str, key: str) -> int:
        """How many times SemCor annotates (lemma, pos) with key."""
        return self._counts.get((lemma, pos), {}).get(key, 0)

    def sense_for(
        self, lemma: str, pos: str, wordnet: WordNetCorpusReader
    ) -> str | None:
        pair = (lemma, pos)
        if pair in self._counts:
            counts = self._counts[pair]
            # max() keeps the first maximum in iteration order: this is the tie rule.
            return max(self._order[pair].keys(), key=counts.__getitem__)
        senses = candidates(wordnet, lemma, pos)
        return senses[0].key if len(senses) == 1 else None

    def predict(
        self, instances: Iterable[Instance], wordnet: WordNetCorpusReader
    ) -> dict[str, str]:
        predictions = {}
        for instance in instances:
            sense = self.sense_for(instance.lemma, instance.pos, wordnet)
            if sense is not None:
                predictions[instance.id] = sense
        return predictions


_MASK_64 = (1 << 64) - 1


def _python2_string_hash(text: str) -> int:
    """hash() of a str in CPython 2.7, 64-bit build."""
    if not text:
        return 0
    x = (ord(text[0]) << 7) & _MASK_64
    for char in text:
        x = ((1000003 * x) & _MASK_64) ^ ord(char)
    x ^= len(text)
    if x >= 1 << 63:  # back to a signed 64-bit value
        x -= 1 << 64
    return -2 if x == -1 else x


class _Python2DictOrder:
    """Order in which a CPython 2.7 dict lists its keys (insertions only).

    The MFS of Raganato et al. (2017) broke ties between equally frequent
    senses by taking the first one listed by a Python 2 dict. That order is not
    the insertion order: each key goes into a slot of a hash table chosen from
    its hash, the table grows as keys are added, and the keys are listed slot
    by slot. This class replays the same slots, so ties are broken the same
    way: 190 of 190 ties on ALL (no simpler rule gets more than 106; D-010).
    """

    def __init__(self) -> None:
        self._slots: list[str | None] = [None] * 8
        self._used = 0

    @staticmethod
    def _insert(slots: list[str | None], key: str) -> bool:
        """Place key with CPython 2.7's probing; return True if it is new."""
        mask = len(slots) - 1
        hash_value = _python2_string_hash(key)
        perturb = hash_value & _MASK_64
        i = hash_value & mask
        while slots[i] is not None and slots[i] != key:
            i = (5 * i + 1 + perturb) & mask
            perturb >>= 5
        is_new = slots[i] is None
        slots[i] = key
        return is_new

    def add(self, key: str) -> None:
        if not self._insert(self._slots, key):
            return
        self._used += 1
        # CPython 2.7 grows the table when it is two thirds full.
        if self._used * 3 >= len(self._slots) * 2:
            min_used = self._used * (2 if self._used > 50000 else 4)
            size = 8
            while size <= min_used:
                size <<= 1
            old_slots, self._slots = self._slots, [None] * size
            for old_key in old_slots:
                if old_key is not None:
                    self._insert(self._slots, old_key)

    def keys(self) -> list[str]:
        return [key for key in self._slots if key is not None]
