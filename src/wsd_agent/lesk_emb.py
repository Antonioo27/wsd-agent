"""Enhanced Lesk with a distributional semantic model (docs/DECISIONS.md, D-013).

The "Leskext+emb" system of Raganato et al. (2017): Basile, Caputo and
Semeraro (2014), "An Enhanced Lesk Word Sense Disambiguation Algorithm
through a Distributional Semantic Model". Details not in the article follow
their code (github.com/pippokill/lesk-wsd-dsm, RevisedLesk.java).

For each candidate sense s of the target word w:

1. Extended gloss: the definition of s (weight 2) plus the definitions of all
   synsets related to s, except antonyms (weight 1). In the article the
   weight is 1/(1+d), d = distance from s: the same 2:1 ratio. Each word k
   gets weight h * IGF_k * (2 or 1), where h is how many times it occurs and
       IGF_k = 1 + log2(|S| / gf_k)
   |S| is the number of senses of w and gf_k how many of their extended
   glosses contain k: a word found in every gloss of w does not help.
2. Vectors: each word has a vector (termvectors_en.bin, the model of their
   repository). The gloss vector is the weighted sum of its word vectors; the
   context vector is the sum of the vectors of the content words of the whole
   document, without the target word. Both are normalised to length 1.
3. Score:
       score(s) = 0.5 * cos(gloss, context) + 0.5 * p(s | w)
       p(s | w) = (t(w, s) + 1) / (#w + |S|)
   t(w, s) is how many times w is tagged with s in WordNet's counts (SemCor),
   #w the sum of those counts over all senses of w (add-one smoothing).
The sense with the highest score is chosen; ties go to the earlier WordNet
sense. Every instance gets an answer.

As in their code, words are lowercased surface forms (the vectors are indexed
by word form, not lemma) and only Lucene's 33 English stopwords are removed.
"""

import math
import re
import struct
from collections import Counter
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from nltk.corpus.reader.wordnet import Synset, WordNetCorpusReader

from wsd_agent.corpus import Corpus, Document, Instance
from wsd_agent.wordnet import Candidate, candidates

DEFAULT_VECTORS = Path(__file__).resolve().parents[2] / "data/basile_dsm/termvectors_en.bin"

# StopAnalyzer.ENGLISH_STOP_WORDS_SET of Lucene 3.6, used by their StandardAnalyzer.
LUCENE_STOPWORDS = frozenset({
    "a", "an", "and", "are", "as", "at", "be", "but", "by", "for", "if", "in",
    "into", "is", "it", "no", "not", "of", "on", "or", "such", "that", "the",
    "their", "then", "there", "these", "they", "this", "to", "was", "will", "with",
})
CONTENT_POS = frozenset({"NOUN", "VERB", "ADJ", "ADV"})
OWN_GLOSS_WEIGHT = 2.0  # maxDepth + 1 - distance, with maxDepth = 1
RELATED_GLOSS_WEIGHT = 1.0
WEIGHT_SIMILARITY = 0.5
WEIGHT_DISTRIBUTION = 0.5
_TOKEN = re.compile(r"[a-z0-9]+")  # approximates Lucene's StandardAnalyzer


def bag_of_words(text: str) -> Counter[str]:
    """Lowercased words of text and how many times each occurs, without stopwords."""
    return Counter(w for w in _TOKEN.findall(text.lower()) if w not in LUCENE_STOPWORDS)


class TermVectors:
    """Word vectors stored in the Lucene format of the SemanticVectors package.

    Layout: a string "-dimensions", a 4-byte integer (the vector length), then
    until the end of the file a word followed by its vector. Strings are a
    variable-length integer (7 bits per byte) plus UTF-8 bytes; numbers are
    big-endian 32-bit floats.
    """

    def __init__(self, words: list[str], matrix: np.ndarray):
        self._index = {word: i for i, word in enumerate(words)}
        self._matrix = matrix
        self.dimensions = matrix.shape[1]

    def __len__(self) -> int:
        return len(self._index)

    def __contains__(self, word: str) -> bool:
        return word in self._index

    def get(self, word: str) -> np.ndarray | None:
        i = self._index.get(word)
        return None if i is None else self._matrix[i]

    @classmethod
    def load(cls, path: str | Path = DEFAULT_VECTORS) -> "TermVectors":
        data = Path(path).read_bytes()
        pos = 0

        def read_vint() -> int:
            nonlocal pos
            value, shift = 0, 0
            while True:
                byte = data[pos]
                pos += 1
                value |= (byte & 0x7F) << shift
                if not byte & 0x80:
                    return value
                shift += 7

        def read_string() -> str:
            nonlocal pos
            length = read_vint()
            text = data[pos : pos + length].decode("utf-8")
            pos += length
            return text

        header = read_string()
        if header != "-dimensions":
            raise ValueError(f"{path}: unexpected header {header!r}")
        (dimensions,) = struct.unpack(">i", data[pos : pos + 4])
        pos += 4
        words, rows = [], []
        while pos < len(data):
            words.append(read_string())
            rows.append(np.frombuffer(data, dtype=">f4", count=dimensions, offset=pos))
            pos += 4 * dimensions
        return cls(words, np.array(rows, dtype=np.float32))


def related_synsets(synset: Synset) -> list[Synset]:
    """Synsets linked to synset by any WordNet relation except antonymy.

    In WordNet antonymy links words, not synsets, so no synset relation is
    excluded here.
    """
    relations = [
        synset.hypernyms(), synset.instance_hypernyms(),
        synset.hyponyms(), synset.instance_hyponyms(),
        synset.member_holonyms(), synset.substance_holonyms(), synset.part_holonyms(),
        synset.member_meronyms(), synset.substance_meronyms(), synset.part_meronyms(),
        synset.topic_domains(), synset.region_domains(), synset.usage_domains(),
        synset.in_topic_domains(), synset.in_region_domains(), synset.in_usage_domains(),
        synset.attributes(), synset.entailments(), synset.causes(),
        synset.also_sees(), synset.verb_groups(), synset.similar_tos(),
    ]
    seen, result = {synset}, []
    for related in relations:
        for other in related:
            if other not in seen:
                seen.add(other)
                result.append(other)
    return result


@dataclass(frozen=True)
class LeskEmbScore:
    candidate: Candidate
    similarity: float  # cosine between extended gloss and context
    probability: float  # p(s | w)
    score: float


class LeskEmb:
    def __init__(self, wordnet: WordNetCorpusReader, vectors: TermVectors):
        self._wordnet = wordnet
        self._vectors = vectors

    def gloss_bags(self, senses: list[Candidate]) -> list[Counter[str]]:
        """Weighted words of each extended gloss, with IGF applied."""
        bags = []
        for candidate in senses:
            synset = self._wordnet.synset(candidate.synset)
            bag: Counter[str] = Counter()
            for word, count in bag_of_words(synset.definition()).items():
                bag[word] += OWN_GLOSS_WEIGHT * count
            for related in related_synsets(synset):
                for word, count in bag_of_words(related.definition()).items():
                    bag[word] += RELATED_GLOSS_WEIGHT * count
            bags.append(bag)
        n_senses = len(senses)
        for bag in bags:
            for word in bag:
                gloss_frequency = sum(word in other for other in bags)
                bag[word] *= 1 + math.log2(n_senses / gloss_frequency)
        return bags

    def sense_probabilities(self, senses: list[Candidate]) -> list[float]:
        """p(s | w) = (t(w, s) + 1) / (#w + |S|), from WordNet's sense counts."""
        counts = [self._wordnet.lemma_from_key(c.key).count() for c in senses]
        total = sum(counts) + len(senses)
        return [(count + 1) / total for count in counts]

    def vector(self, bag: Counter[str]) -> np.ndarray:
        """Weighted sum of the word vectors, normalised (zero if no word is known)."""
        total = np.zeros(self._vectors.dimensions, dtype=np.float64)
        for word, weight in bag.items():
            v = self._vectors.get(word)
            if v is not None:
                total += weight * v
        norm = np.linalg.norm(total)
        return total / norm if norm > 0 else total

    def document_context(self, document: Document) -> Counter[str]:
        """Words of all content tokens (NOUN, VERB, ADJ, ADV) of the document."""
        bag: Counter[str] = Counter()
        for sentence in document.sentences:
            for token in sentence.tokens:
                if token.pos in CONTENT_POS:
                    bag.update(bag_of_words(token.text))
        return bag

    def scores(self, instance: Instance, document_bag: Counter[str]) -> list[LeskEmbScore]:
        senses = candidates(self._wordnet, instance.lemma, instance.pos)
        if not senses:
            return []
        context = self.vector(document_bag - bag_of_words(instance.text))
        probabilities = self.sense_probabilities(senses)
        result = []
        for candidate, bag, probability in zip(senses, self.gloss_bags(senses), probabilities):
            similarity = float(self.vector(bag) @ context)
            score = WEIGHT_SIMILARITY * similarity + WEIGHT_DISTRIBUTION * probability
            result.append(LeskEmbScore(candidate, similarity, probability, score))
        return result

    def predict_document(self, document: Document) -> Iterator[tuple[str, str]]:
        document_bag = self.document_context(document)
        for instance in document.instances():
            scores = self.scores(instance, document_bag)
            if scores:
                # max() keeps the first maximum: ties go to the earlier WordNet sense.
                yield instance.id, max(scores, key=lambda s: s.score).candidate.key

    def predict(self, corpus: Corpus) -> dict[str, str]:
        predictions = {}
        for document in corpus.documents:
            predictions.update(self.predict_document(document))
        return predictions
