"""Tests for the scores on subsets of a dataset."""

import json
import shutil
from pathlib import Path

import pytest

from wsd_agent.breakdown import (
    POLYSEMY_LABELS,
    POS_LABELS,
    GroupScore,
    label_counts,
    polysemy_labels,
    pos_labels,
    route_labels,
    score_groups,
)
from wsd_agent.corpus import load_corpus
from wsd_agent.predictions import Score
from wsd_agent.wordnet import DEFAULT_DATA_DIR, load_wordnet

FRAMEWORK = Path(__file__).resolve().parents[1] / "data/WSD_Evaluation_Framework"
ALL_DIR = FRAMEWORK / "Evaluation_Datasets/ALL"
ALL_GOLD = ALL_DIR / "ALL.gold.key.txt"
OUTPUTS = FRAMEWORK / "Output_Systems_ALL"

needs_java = pytest.mark.skipif(
    shutil.which("java") is None or shutil.which("javac") is None, reason="Java not available"
)
needs_data = pytest.mark.skipif(not ALL_GOLD.exists(), reason="dataset not downloaded")
needs_wordnet = pytest.mark.skipif(
    not (DEFAULT_DATA_DIR / "corpora/wordnet.zip").exists(), reason="WordNet not downloaded"
)


# --- labels -------------------------------------------------------------------


def _write_outcomes(path, routes):
    path.write_text("".join(json.dumps({"instance_id": i, "route": r}) + "\n"
                            for i, r in routes.items()))


def test_route_labels_group_every_route_after_a_disagreement(tmp_path):
    path = tmp_path / "outcomes.jsonl"
    _write_outcomes(path, {"a": "monosemous", "b": "accepted", "c": "deepened",
                           "d": "fallback", "e": "agent", "f": "no-evidence", "g": "no-answer"})
    assert route_labels(path) == {
        "a": "monosemous", "b": "agreement", "c": "disagreement", "d": "disagreement",
        "e": "disagreement", "f": "disagreement", "g": "disagreement",
    }


def test_route_labels_reject_an_unknown_route(tmp_path):
    path = tmp_path / "outcomes.jsonl"
    _write_outcomes(path, {"a": "no-candidates"})
    with pytest.raises(ValueError, match="unknown route"):
        route_labels(path)


@needs_data
@needs_wordnet
def test_labels_cover_all_instances_with_the_counts_of_data_notes():
    instances = list(load_corpus(ALL_DIR / "ALL.data.xml").instances())
    pos = pos_labels(instances)
    polysemy = polysemy_labels(instances, load_wordnet())
    assert len(pos) == len(polysemy) == 7253
    # docs/DATA_NOTES.md, section 5.
    assert label_counts(pos, POS_LABELS) == {"NOUN": 4300, "VERB": 1652, "ADJ": 955, "ADV": 346}
    assert label_counts(polysemy, POLYSEMY_LABELS) == {
        "1": 1316, "2-3": 1856, "4-7": 2423, "8-15": 1271, "16+": 387,
    }


# --- scores ---------------------------------------------------------------------


@needs_java
def test_score_groups_scores_each_subset_on_its_own(tmp_path):
    gold = tmp_path / "gold.key"
    gold.write_text("a x%1\nb y%1 y%2\nc z%1\nd w%1\n")
    predictions = tmp_path / "predictions.key"
    predictions.write_text("a x%1\nb y%2\nc z%9\n")  # d unanswered
    labels = {"a": "G1", "b": "G1", "c": "G2", "d": "G2"}

    scores = score_groups(gold, predictions, labels, ["G1", "G2"])

    assert scores["G1"] == GroupScore(2, 2, Score(100.0, 100.0, 100.0))
    # c wrong, d unanswered: P = 0/1, R = 0/2.
    assert scores["G2"] == GroupScore(2, 1, Score(0.0, 0.0, 0.0))


def test_score_groups_rejects_a_gold_instance_without_label(tmp_path):
    gold = tmp_path / "gold.key"
    gold.write_text("a x%1\nb y%1\n")
    predictions = tmp_path / "predictions.key"
    predictions.write_text("a x%1\n")
    with pytest.raises(ValueError, match="without a label"):
        score_groups(gold, predictions, {"a": "G1"}, ["G1"])


def test_score_groups_rejects_a_prediction_not_in_the_gold_file(tmp_path):
    gold = tmp_path / "gold.key"
    gold.write_text("a x%1\n")
    predictions = tmp_path / "predictions.key"
    predictions.write_text("a x%1\nz q%1\n")
    with pytest.raises(ValueError, match="not in the gold file"):
        score_groups(gold, predictions, {"a": "G1"}, ["G1"])


@needs_java
@needs_data
@pytest.mark.parametrize("system, table4", [
    # F1 per NOUN, VERB, ADJ, ADV in Table 4 of Raganato et al. (2017).
    ("IMS_semcor", (70.4, 56.1, 75.6, 82.9)),
    ("WNFirstsense", (67.6, 50.3, 74.3, 80.9)),
])
def test_score_groups_reproduces_table_4_of_the_paper(system, table4):
    labels = pos_labels(load_corpus(ALL_DIR / "ALL.data.xml").instances())
    scores = score_groups(ALL_GOLD, OUTPUTS / f"{system}.key", labels, POS_LABELS)
    assert tuple(scores[pos].score.f1 for pos in POS_LABELS) == table4
