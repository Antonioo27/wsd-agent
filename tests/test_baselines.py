"""Tests for the most-frequent-sense baselines."""

import shutil
from pathlib import Path

import pytest

from wsd_agent.baselines import SemCorMFS, _Python2DictOrder, wn_first_sense
from wsd_agent.corpus import load_corpus
from wsd_agent.gold import load_gold
from wsd_agent.predictions import Score, run_scorer, write_predictions
from wsd_agent.wordnet import DEFAULT_DATA_DIR, load_wordnet

FRAMEWORK = Path(__file__).resolve().parents[1] / "data/WSD_Evaluation_Framework"
SEMCOR = FRAMEWORK / "Training_Corpora/SemCor"
ALL_DIR = FRAMEWORK / "Evaluation_Datasets/ALL"
OUTPUTS = FRAMEWORK / "Output_Systems_ALL"

pytestmark = pytest.mark.skipif(
    not SEMCOR.exists() or not (DEFAULT_DATA_DIR / "corpora/wordnet.zip").exists(),
    reason="dataset or WordNet not downloaded",
)


@pytest.fixture(scope="module")
def wn():
    return load_wordnet()


@pytest.fixture(scope="module")
def mfs():
    return SemCorMFS(
        load_corpus(SEMCOR / "semcor.data.xml"), load_gold(SEMCOR / "semcor.gold.key.txt")
    )


@pytest.fixture(scope="module")
def all_instances():
    return list(load_corpus(ALL_DIR / "ALL.data.xml").instances())


def official(name):
    return {i: keys[0] for i, keys in load_gold(OUTPUTS / f"{name}.key").items()}


def test_python2_dict_order_is_not_insertion_order():
    # Keys of "note" in SemCor, inserted in this order; Python 2 lists them differently.
    order = _Python2DictOrder()
    for key in ["note%1:10:00::", "note%1:10:03::", "note%1:10:00::"]:
        order.add(key)
    assert sorted(order.keys()) == ["note%1:10:00::", "note%1:10:03::"]  # no duplicates


def test_bank_differs_between_the_two_baselines(mfs, wn):
    # WordNet's first sense is the river bank; in SemCor the financial sense wins 20 to 14.
    assert mfs.sense_count("bank", "NOUN", "bank%1:14:00::") == 20
    assert mfs.sense_count("bank", "NOUN", "bank%1:17:01::") == 14
    assert mfs.sense_for("bank", "NOUN", wn) == "bank%1:14:00::"


def test_ties_follow_the_paper(mfs, wn):
    # note: 13 vs 13, band: 7 vs 7; the paper picked the second WordNet sense in both.
    assert mfs.sense_count("note", "NOUN", "note%1:10:00::") == 13
    assert mfs.sense_count("note", "NOUN", "note%1:10:03::") == 13
    assert mfs.sense_for("note", "NOUN", wn) == "note%1:10:03::"
    assert mfs.sense_for("band", "NOUN", wn) == "band%1:14:00::"


def test_unseen_lemmas(mfs, wn):
    # Never annotated in SemCor: monosemous -> its only sense; polysemous -> no answer.
    assert mfs.sense_for("change_ringing", "NOUN", wn) == "change_ringing%1:04:00::"
    assert mfs.sense_for("ringer", "NOUN", wn) is None


def test_mfs_identical_to_the_paper_output(mfs, wn, all_instances):
    predictions = mfs.predict(all_instances, wn)
    assert len(predictions) == 7031  # 222 abstentions
    assert predictions == official("MFS_semcor")


def test_wn_first_sense_identical_to_the_paper_output(wn, all_instances):
    assert wn_first_sense(all_instances, wn) == official("WNFirstsense")


@pytest.mark.skipif(shutil.which("java") is None, reason="Java not available")
def test_scores_on_all_match_table_4(mfs, wn, all_instances, tmp_path):
    gold = ALL_DIR / "ALL.gold.key.txt"
    for predictions, expected in [
        (mfs.predict(all_instances, wn), Score(65.9, 63.8, 64.8)),
        (wn_first_sense(all_instances, wn), Score(65.2, 65.2, 65.2)),
    ]:
        path = tmp_path / "p.key"
        write_predictions(predictions, path)
        assert run_scorer(gold, path)[0] == expected
