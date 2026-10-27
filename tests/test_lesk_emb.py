"""Tests for Lesk + distributional vectors (skipped when the data are missing)."""

import shutil
from pathlib import Path

import numpy as np
import pytest

from wsd_agent.corpus import load_corpus
from wsd_agent.lesk_emb import (
    DEFAULT_VECTORS,
    LeskEmb,
    TermVectors,
    bag_of_words,
    related_synsets,
)
from wsd_agent.predictions import Score, run_scorer, write_predictions
from wsd_agent.wordnet import DEFAULT_DATA_DIR, candidates, load_wordnet

SE07_DIR = (
    Path(__file__).resolve().parents[1]
    / "data/WSD_Evaluation_Framework/Evaluation_Datasets/semeval2007"
)

pytestmark = pytest.mark.skipif(
    not DEFAULT_VECTORS.exists() or not (DEFAULT_DATA_DIR / "corpora/wordnet.zip").exists(),
    reason="vectors or WordNet not downloaded",
)


@pytest.fixture(scope="module")
def vectors():
    return TermVectors.load()


@pytest.fixture(scope="module")
def wn():
    return load_wordnet()


def test_bag_of_words_removes_lucene_stopwords():
    assert bag_of_words("The bank and the river bank, near the bank.") == {
        "bank": 3, "river": 1, "near": 1,
    }


def test_vector_file(vectors):
    assert len(vectors) == 100_000
    assert vectors.dimensions == 400
    v = vectors.get("mortgage")
    assert v is not None and np.linalg.norm(v) == pytest.approx(1.0, abs=1e-5)
    assert vectors.get("notawordatall") is None
    assert "mortgages" in vectors and "deposits" in vectors  # word forms, not lemmas


def test_related_synsets_of_bank(wn):
    financial = wn.synset("depository_financial_institution.n.01")
    names = {s.name() for s in related_synsets(financial)}
    assert "financial_institution.n.01" in names  # hypernym
    assert "commercial_bank.n.01" in names  # hyponym
    assert financial.name() not in names


def test_sense_probabilities_of_bank(wn, vectors):
    senses = candidates(wn, "bank", "NOUN")
    p = LeskEmb(wn, vectors).sense_probabilities(senses)
    # WordNet counts 25, 20, 2, 1 and six zeros: total 48, plus 10 senses.
    assert p[0] == pytest.approx(26 / 58)
    assert p[1] == pytest.approx(21 / 58)
    assert p[4] == pytest.approx(1 / 58)
    assert sum(p) == pytest.approx(1.0)


def test_igf_down_weights_words_shared_by_all_glosses(wn, vectors):
    senses = candidates(wn, "research", "NOUN")  # two senses
    bags = LeskEmb(wn, vectors).gloss_bags(senses)
    raw = []
    for c in senses:  # weights before IGF: 2 for the own gloss, 1 for related glosses
        synset = wn.synset(c.synset)
        bag = {w: 2 * n for w, n in bag_of_words(synset.definition()).items()}
        for related in related_synsets(synset):
            for w, n in bag_of_words(related.definition()).items():
                bag[w] = bag.get(w, 0) + n
        raw.append(bag)
    for bag, raw_bag in zip(bags, raw):
        for word, weight in bag.items():
            in_both = word in raw[0] and word in raw[1]
            # IGF = 1 + log2(2 / gf): 1 if the word is in both glosses, 2 otherwise.
            assert weight == pytest.approx(raw_bag[word] * (1 if in_both else 2))


@pytest.mark.skipif(
    not SE07_DIR.exists() or shutil.which("java") is None,
    reason="dataset or Java not available",
)
def test_dev_set_score(wn, vectors, tmp_path):
    corpus = load_corpus(SE07_DIR / "semeval2007.data.xml")
    predictions = LeskEmb(wn, vectors).predict(corpus)
    assert len(predictions) == 455  # it always answers
    write_predictions(predictions, tmp_path / "p.key")
    score, _ = run_scorer(SE07_DIR / "semeval2007.gold.key.txt", tmp_path / "p.key")
    assert score == Score(56.5, 56.5, 56.5)
