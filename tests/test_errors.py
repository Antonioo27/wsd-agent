"""Tests for the WordNet relation between a wrong sense and the gold one."""

import pytest

from wsd_agent.errors import (
    RELATIONS,
    chance_relations,
    error_relation,
    mean_shares,
    relation,
    shares,
    stratified_sample,
    stratified_shares,
)
from wsd_agent.wordnet import DEFAULT_DATA_DIR, candidates, load_wordnet

needs_wordnet = pytest.mark.skipif(
    not (DEFAULT_DATA_DIR / "corpora/wordnet.zip").exists(),
    reason="WordNet not downloaded",
)


@pytest.fixture(scope="module")
def wn():
    return load_wordnet()


@needs_wordnet
def test_relations_of_nouns(wn):
    dog, s = wn.synset("dog.n.01"), wn.synset
    assert relation(dog, dog) == "same-synset"
    assert relation(dog, s("canine.n.02")) == "parent-child"  # hypernym of dog
    assert relation(s("canine.n.02"), dog) == "parent-child"  # symmetric
    assert relation(dog, s("wolf.n.01")) == "sisters"  # both hyponyms of canine.n.02
    assert relation(dog, s("cat.n.01")) == "same-supersense"  # both noun.animal
    assert relation(dog, s("bank.n.01")) == "unrelated"  # noun.object


@needs_wordnet
def test_adjective_satellites_use_the_head_of_their_cluster(wn):
    ancient_past = wn.lemma_from_key("ancient%5:00:00:past:00").synset()
    ancient_old = wn.lemma_from_key("ancient%5:00:00:old:02").synset()
    assert relation(ancient_past, wn.synset("past.a.01")) == "parent-child"
    # Heads past and old: no parent in common, both in adj.all.
    assert relation(ancient_past, ancient_old) == "same-supersense"


@needs_wordnet
def test_the_closest_gold_key_counts(wn):
    # fall.v.32 against fall.v.03: different hypernyms, both verb.change.
    assert error_relation(wn, "fall%2:30:13::", ["fall%2:30:08::"]) == "same-supersense"
    dog_key = wn.synset("dog.n.01").lemmas()[0].key()
    wolf_key = wn.synset("wolf.n.01").lemmas()[0].key()
    bank_key = wn.synset("bank.n.01").lemmas()[0].key()
    assert error_relation(wn, dog_key, [bank_key, wolf_key]) == "sisters"
    with pytest.raises(ValueError, match="not an error"):
        error_relation(wn, dog_key, [dog_key])


@needs_wordnet
def test_chance_is_the_share_among_the_wrong_candidates(wn):
    keys = [c.key for c in candidates(wn, "fall", "VERB")]
    chance = chance_relations(wn, keys, ["fall%2:30:08::"])
    assert sum(chance.values()) == pytest.approx(1.0)
    expected = [error_relation(wn, k, ["fall%2:30:08::"]) for k in keys
                if k != "fall%2:30:08::"]
    assert chance["same-supersense"] == pytest.approx(
        expected.count("same-supersense") / len(keys[1:]))
    assert chance_relations(wn, ["fall%2:30:08::"], ["fall%2:30:08::"]) is None


def test_shares_and_their_mean():
    assert shares(["sisters", "sisters", "unrelated", "parent-child"]) == {
        "same-synset": 0.0, "parent-child": 0.25, "sisters": 0.5,
        "same-supersense": 0.0, "unrelated": 0.25}
    assert shares([]) == dict.fromkeys(RELATIONS, 0.0)
    with pytest.raises(ValueError, match="unknown relations"):
        shares(["cousins"])
    a, b = dict.fromkeys(RELATIONS, 0.0), dict.fromkeys(RELATIONS, 0.0)
    a["sisters"], b["unrelated"] = 1.0, 1.0
    assert mean_shares([a, b])["sisters"] == 0.5


def test_stratified_sample_is_reproducible_and_order_free():
    groups = {"a": [f"a{k}" for k in range(20)], "b": ["b1", "b2", "b3"]}
    sizes = {"a": 5, "b": 3}
    first = stratified_sample(groups, sizes, seed=1)
    assert first == stratified_sample({"b": groups["b"][::-1], "a": groups["a"][::-1]},
                                      sizes, seed=1)
    assert len(first["a"]) == 5 and set(first["a"]) <= set(groups["a"])
    assert first["b"] == ["b1", "b2", "b3"]
    assert first != stratified_sample(groups, sizes, seed=2)
    with pytest.raises(ValueError, match="4 requested, 3 available"):
        stratified_sample(groups, {"a": 1, "b": 4}, seed=1)


def test_stratified_shares_weigh_each_stratum_by_its_size():
    samples = {"a": ["x", "x", "y", "y"], "b": ["x", "y", "y", "y"]}
    population = {"a": 100, "b": 300}
    est = stratified_shares(samples, population, ["x", "y", "z"])
    # x: 100/400 * 2/4 + 300/400 * 1/4 = 0.3125, not the raw 3/8 of the sample.
    assert est == pytest.approx({"x": 0.3125, "y": 0.6875, "z": 0.0})
    with pytest.raises(ValueError, match="unknown labels"):
        stratified_shares(samples, population, ["x"])
    with pytest.raises(ValueError, match="same strata"):
        stratified_shares(samples, {"a": 100}, ["x", "y"])
    with pytest.raises(ValueError, match="non-empty"):
        stratified_shares({"a": [], "b": ["x"]}, population, ["x"])
