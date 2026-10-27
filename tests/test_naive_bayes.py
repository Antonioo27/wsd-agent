"""Tests for the Naive Bayes classifier trained on SemCor."""

import math
import shutil
from pathlib import Path

import pytest

from wsd_agent.corpus import Instance, Sentence, Token, load_corpus
from wsd_agent.gold import load_gold
from wsd_agent.lesk import load_stopwords
from wsd_agent.naive_bayes import NaiveBayesWSD
from wsd_agent.predictions import Score, run_scorer, write_predictions
from wsd_agent.wordnet import DEFAULT_DATA_DIR, load_wordnet

FRAMEWORK = Path(__file__).resolve().parents[1] / "data/WSD_Evaluation_Framework"
SEMCOR = FRAMEWORK / "Training_Corpora/SemCor"
SE07 = FRAMEWORK / "Evaluation_Datasets/semeval2007"

pytestmark = pytest.mark.skipif(
    not SEMCOR.exists() or not (DEFAULT_DATA_DIR / "corpora/stopwords.zip").exists(),
    reason="SemCor, WordNet or stopwords not downloaded",
)


@pytest.fixture(scope="module")
def nb():
    return NaiveBayesWSD(
        load_corpus(SEMCOR / "semcor.data.xml"),
        load_gold(SEMCOR / "semcor.gold.key.txt"),
        load_wordnet(),
        load_stopwords(),
    )


@pytest.fixture(scope="module")
def reported():
    return list(load_corpus(SE07 / "semeval2007.data.xml").instances())[2]


def make_instance(lemma, pos, context_lemmas):
    """An instance whose sentence is the target followed by NOUN context words."""
    tokens = (Token(lemma, lemma, pos, "t"),) + tuple(
        Token(w, w, "NOUN") for w in context_lemmas
    )
    return Instance("t", lemma, pos, lemma, 0, Sentence("s", tokens))


def test_features_of_reported(nb, reported):
    assert nb.features(reported) == {
        "american", "association", "colleague", "editorial", "homeless", "ill",
        "issue", "journal", "medical", "oct.", "refer", "research", "sept.",
    }


def test_words_never_seen_with_the_lemma_are_ignored(nb, reported):
    scores = nb.scores(reported)
    # Only 4 of the 13 context words occur with "report" (verb) in SemCor.
    assert scores[0].used_features == {"american", "issue", "journal", "medical"}
    # With them: sense #1 wins (issue x3, journal, american), not sense #3.
    assert nb.sense_for(reported) == "report%2:32:00::"


def test_prior_is_the_mfs(nb, reported):
    priors = {s.candidate.key: s.log_prior for s in nb.scores(reported)}
    assert priors["report%2:32:00::"] == pytest.approx(math.log(64 / 135))
    assert priors["report%2:32:04::"] == pytest.approx(math.log(52 / 135))


def test_without_known_context_it_answers_like_the_mfs(nb):
    # No context word was ever seen with "bank": only P(s) counts (20 vs 14).
    instance = make_instance("bank", "NOUN", ["xyzzy", "plugh"])
    assert all(not s.used_features for s in nb.scores(instance))
    assert nb.sense_for(instance) == "bank%1:14:00::"


def test_context_can_change_the_answer(nb):
    # "river" and "water" occur with the sloping-land sense of "bank" in SemCor.
    instance = make_instance("bank", "NOUN", ["river", "water"])
    assert nb.sense_for(instance) == "bank%1:17:01::"


def test_lemmas_never_seen_in_semcor(nb):
    assert nb.sense_for(make_instance("change_ringing", "NOUN", [])) == "change_ringing%1:04:00::"
    assert nb.sense_for(make_instance("ringer", "NOUN", [])) is None


@pytest.mark.skipif(shutil.which("java") is None, reason="Java not available")
def test_dev_set_score(nb, tmp_path):
    predictions = nb.predict(load_corpus(SE07 / "semeval2007.data.xml").instances())
    assert len(predictions) == 440  # 15 polysemous lemmas never seen in SemCor
    write_predictions(predictions, tmp_path / "p.key")
    score, _ = run_scorer(SE07 / "semeval2007.gold.key.txt", tmp_path / "p.key")
    assert score == Score(58.0, 56.0, 57.0)
