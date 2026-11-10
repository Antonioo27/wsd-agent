"""How close a wrong sense is to the right one in WordNet (docs/DECISIONS.md, D-027).

A wrong answer is compared with the gold sense through the structure of
WordNet, from the closest relation to the farthest:

- same-synset: a different sense key of the same synset (should not happen:
  the candidates have one key per synset, D-007);
- parent-child: one synset is the direct parent of the other. For nouns and
  verbs the parent is the hypernym (or instance hypernym); for an adjective
  satellite it is the head adjective of its cluster ("ancient" in the sense
  "belonging to times long past" has head "past");
- sisters: the two synsets have a direct parent in common (two hyponyms of the
  same synset, or two satellites of the same head);
- same-supersense: same lexicographer file (e.g. verb.change), the field after
  the "%" of the sense key. Adjectives are almost all in adj.all and adverbs
  all in adv.all, so for them this relation says little;
- unrelated: none of the above.

With several gold keys the closest relation counts. To tell whether the
errors are closer than chance, chance_relations gives the share of each
relation among all the wrong candidates of the instance: what a system
choosing a wrong sense at random would get.
"""

import random
from collections import Counter
from collections.abc import Iterable, Sequence

from nltk.corpus.reader.wordnet import Synset, WordNetCorpusReader

RELATIONS = ("same-synset", "parent-child", "sisters", "same-supersense", "unrelated")

# Strata of the sample of v2 errors (D-027): the routes of the v2 outcomes in each.
STRATA = {
    "accepted": ("accepted",),
    "loop": ("agent",),
    "fallback": ("fallback", "no-evidence"),
}
# Categories of the annotated sample (D-027), one main category per error.
CATEGORIES = (
    "fine-grained",
    "questionable-gold",
    "insufficient-context",
    "misleading-tool",
    "frequency-bias",
    "dataset-error",
    "model-error",
)


def _parents(synset: Synset) -> set[Synset]:
    if synset.pos() == "s":  # adjective satellite: the head of its cluster
        return set(synset.similar_tos())
    return set(synset.hypernyms() + synset.instance_hypernyms())


def relation(a: Synset, b: Synset) -> str:
    """The closest relation between two synsets, one of RELATIONS."""
    if a == b:
        return "same-synset"
    parents_a, parents_b = _parents(a), _parents(b)
    if a in parents_b or b in parents_a:
        return "parent-child"
    if parents_a & parents_b:
        return "sisters"
    if a.lexname() == b.lexname():
        return "same-supersense"
    return "unrelated"


def error_relation(
    wordnet: WordNetCorpusReader, predicted_key: str, gold_keys: Sequence[str]
) -> str:
    """Relation between a wrong predicted sense and the closest gold sense."""
    if predicted_key in gold_keys:
        raise ValueError(f"{predicted_key} is a gold key: not an error")
    predicted = wordnet.lemma_from_key(predicted_key).synset()
    relations = [relation(predicted, wordnet.lemma_from_key(k).synset()) for k in gold_keys]
    return min(relations, key=RELATIONS.index)


def chance_relations(
    wordnet: WordNetCorpusReader, candidate_keys: Iterable[str], gold_keys: Sequence[str]
) -> dict[str, float] | None:
    """Share of each relation among the wrong candidates (None if there are none)."""
    wrong = [k for k in candidate_keys if k not in gold_keys]
    if not wrong:
        return None
    counts = Counter(error_relation(wordnet, k, gold_keys) for k in wrong)
    return {r: counts[r] / len(wrong) for r in RELATIONS}


def shares(labels: Iterable[str]) -> dict[str, float]:
    """Share of each relation in a list of relations (all 0 if the list is empty)."""
    counts = Counter(labels)
    if unknown := set(counts) - set(RELATIONS):
        raise ValueError(f"unknown relations: {sorted(unknown)}")
    total = sum(counts.values())
    return {r: counts[r] / total if total else 0.0 for r in RELATIONS}


def mean_shares(distributions: Sequence[dict[str, float]]) -> dict[str, float]:
    """Average of several distributions over RELATIONS (e.g. chance, one per error)."""
    if not distributions:
        return {r: 0.0 for r in RELATIONS}
    return {r: sum(d[r] for d in distributions) / len(distributions) for r in RELATIONS}


def stratified_sample(
    groups: dict[str, Iterable[str]], sizes: dict[str, int], seed: int
) -> dict[str, list[str]]:
    """A random sample of sizes[g] ids from each group g, the same for the same seed.

    The ids of each group are sorted before sampling, so the sample does not
    depend on the order in which they were collected.
    """
    if groups.keys() != sizes.keys():
        raise ValueError("groups and sizes must have the same names")
    rng = random.Random(seed)
    sample = {}
    for name in sorted(groups):
        ids = sorted(groups[name])
        if sizes[name] > len(ids):
            raise ValueError(f"group {name}: {sizes[name]} requested, {len(ids)} available")
        sample[name] = sorted(rng.sample(ids, sizes[name]))
    return sample


def stratified_shares(
    samples: dict[str, Sequence[str]], population: dict[str, int], labels: Sequence[str]
) -> dict[str, float]:
    """Estimated share of each label in the whole population, from a stratified sample.

    Stratum s holds population[s] of the N items and its sample is samples[s].
    Each stratum weighs population[s] / N:
        share(label) = sum over s of (population[s] / N) * (count of label in samples[s]
                       / len(samples[s]))
    so a stratum sampled at a higher rate does not count more than its size.
    """
    if samples.keys() != population.keys():
        raise ValueError("samples and population must have the same strata")
    if unknown := {x for s in samples.values() for x in s} - set(labels):
        raise ValueError(f"unknown labels: {sorted(unknown)}")
    if any(not s for s in samples.values()):
        raise ValueError("every stratum needs a non-empty sample")
    total = sum(population.values())
    return {
        label: sum(population[s] / total * samples[s].count(label) / len(samples[s])
                   for s in samples)
        for label in labels
    }
