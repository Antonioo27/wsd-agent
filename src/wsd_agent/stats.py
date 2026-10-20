"""Descriptive statistics of a WSD dataset (docs/DATA_NOTES.md, section 5).

The definitions follow Raganato et al. (2017), Tables 1 and 3:
- word types: distinct (lemma, PoS) pairs among the instances;
- sense types: distinct sense keys in the gold standard (all keys of each line);
- ambiguity: total number of candidate senses divided by the number of instances.
"""

from collections import Counter
from dataclasses import dataclass

from nltk.corpus.reader.wordnet import WordNetCorpusReader

from wsd_agent.corpus import Corpus
from wsd_agent.gold import GoldKeys
from wsd_agent.wordnet import candidates

POS_TAGS = ("NOUN", "VERB", "ADJ", "ADV")

# Instances grouped by number of candidates: (label, min, max); max=None is open.
POLYSEMY_BINS = (
    ("1", 1, 1),
    ("2-3", 2, 3),
    ("4-7", 4, 7),
    ("8-15", 8, 15),
    ("16+", 16, None),
)


@dataclass(frozen=True)
class DatasetStats:
    name: str
    documents: int
    sentences: int
    tokens: int  # context words + instances
    instances: int
    instances_by_pos: dict[str, int]
    multi_gold: int  # instances with more than one gold key
    word_types: int
    sense_types: int
    ambiguity: float
    ambiguity_by_pos: dict[str, float]
    max_candidates: int
    monosemous: int  # instances with a single candidate
    polysemy_bins: dict[str, int]


def polysemy_bin(n_candidates: int) -> str:
    """Label of the POLYSEMY_BINS group that contains n_candidates."""
    for label, low, high in POLYSEMY_BINS:
        if n_candidates >= low and (high is None or n_candidates <= high):
            return label
    raise ValueError(f"no polysemy bin for {n_candidates} candidates")


def compute_stats(
    name: str, corpus: Corpus, gold: GoldKeys, wordnet: WordNetCorpusReader
) -> DatasetStats:
    sentences = list(corpus.sentences())
    instances = list(corpus.instances())

    n_candidates: dict[tuple[str, str], int] = {}
    for instance in instances:
        pair = (instance.lemma, instance.pos)
        if pair not in n_candidates:
            n_candidates[pair] = len(candidates(wordnet, *pair))
    counts = [n_candidates[(i.lemma, i.pos)] for i in instances]

    by_pos = Counter(i.pos for i in instances)
    candidates_by_pos = Counter()
    for instance, count in zip(instances, counts):
        candidates_by_pos[instance.pos] += count

    bins = Counter(polysemy_bin(count) for count in counts)
    return DatasetStats(
        name=name,
        documents=len(corpus.documents),
        sentences=len(sentences),
        tokens=sum(len(s.tokens) for s in sentences),
        instances=len(instances),
        instances_by_pos={pos: by_pos[pos] for pos in POS_TAGS},
        multi_gold=sum(len(gold[i.id]) > 1 for i in instances),
        word_types=len(n_candidates),
        sense_types=len({key for i in instances for key in gold[i.id]}),
        ambiguity=sum(counts) / len(instances),
        ambiguity_by_pos={
            pos: candidates_by_pos[pos] / by_pos[pos] for pos in POS_TAGS if by_pos[pos]
        },
        max_candidates=max(counts),
        monosemous=bins["1"],
        polysemy_bins={label: bins[label] for label, _, _ in POLYSEMY_BINS},
    )
