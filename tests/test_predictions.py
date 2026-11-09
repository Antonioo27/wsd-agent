"""Tests for the prediction writer, the scorer wrapper and the run folders."""

import json
import shutil
from pathlib import Path

import pytest

from wsd_agent.corpus import load_corpus
from wsd_agent.gold import load_gold
from wsd_agent.predictions import (
    Score,
    _java_release,
    latest_run,
    parse_scorer_output,
    run_scorer,
    save_run,
    write_predictions,
)
from wsd_agent.wordnet import DEFAULT_DATA_DIR, candidates, load_wordnet

FRAMEWORK = Path(__file__).resolve().parents[1] / "data/WSD_Evaluation_Framework"
EVAL_DIR = FRAMEWORK / "Evaluation_Datasets"
ALL_XML = EVAL_DIR / "ALL/ALL.data.xml"
ALL_GOLD = EVAL_DIR / "ALL/ALL.gold.key.txt"
SE07_GOLD = EVAL_DIR / "semeval2007/semeval2007.gold.key.txt"

needs_java_and_data = pytest.mark.skipif(
    shutil.which("java") is None or shutil.which("javac") is None or not ALL_GOLD.exists(),
    reason="Java or dataset not available",
)


# --- writer -----------------------------------------------------------------


def test_write_predictions_format(tmp_path):
    path = tmp_path / "p.key"
    write_predictions({"d0.s0.t0": "bank%1:14:00::", "d0.s0.t1": "go%2:38:00::"}, path)
    assert path.read_text(encoding="utf-8") == (
        "d0.s0.t0 bank%1:14:00::\nd0.s0.t1 go%2:38:00::\n"
    )


@pytest.mark.parametrize(
    "instance_id, sense_key",
    [
        ("d0.s0.t0", ""),  # empty answer
        ("", "bank%1:14:00::"),  # empty id
        ("d0.s0.t0", "bank%1:14:00:: go%2:38:00::"),  # two answers in one value
        ("d0.s0.t0", "bank%1:14:00::\t"),  # tab
        ("d0 s0", "bank%1:14:00::"),  # space inside the id
    ],
)
def test_write_predictions_rejects_malformed_values(tmp_path, instance_id, sense_key):
    with pytest.raises(ValueError, match="invalid prediction"):
        write_predictions({instance_id: sense_key}, tmp_path / "p.key")


# --- scorer output ----------------------------------------------------------


def test_parse_scorer_output():
    assert parse_scorer_output("P=\t65.9%\nR=\t63.8%\nF1=\t64.8%\n") == Score(65.9, 63.8, 64.8)


@pytest.mark.parametrize(
    "output, message",
    [
        ("P=\tNaN%\nR=\t0.0%\nF1=\tNaN%\n", "NaN"),
        ("line number 1 not complete: x\nP=\t1.0%\nR=\t1.0%\nF1=\t1.0%\n", "unexpected"),
        ("P=\t1.0%\nR=\t1.0%\n", "incomplete"),
    ],
)
def test_parse_scorer_output_rejects_bad_output(output, message):
    with pytest.raises(ValueError, match=message):
        parse_scorer_output(output)


@pytest.mark.parametrize("java, release", [("21.0.12.1", 21), ("25", 25), ("1.8.0_412", 8)])
def test_java_release(java, release):
    assert _java_release(java) == release


# --- end to end with the official scorer -----------------------------------


@needs_java_and_data
def test_gold_through_the_writer_scores_100(tmp_path):
    gold = load_gold(SE07_GOLD)
    path = tmp_path / "p.key"
    write_predictions({i: keys[0] for i, keys in gold.items()}, path)
    score, _ = run_scorer(SE07_GOLD, path)
    assert score == Score(100.0, 100.0, 100.0)


@needs_java_and_data
@pytest.mark.skipif(
    not (DEFAULT_DATA_DIR / "corpora/wordnet.zip").exists(), reason="WordNet not downloaded"
)
def test_first_candidate_reproduces_wn_first_sense_on_all(tmp_path):
    wn = load_wordnet()
    predictions = {}
    for instance in load_corpus(ALL_XML).instances():
        senses = candidates(wn, instance.lemma, instance.pos)
        predictions[instance.id] = senses[0].key
    path = tmp_path / "p.key"
    write_predictions(predictions, path)

    # Same answers as the paper's WN first sense output, line by line...
    official = (FRAMEWORK / "Output_Systems_ALL/WNFirstsense.key").read_text().splitlines()
    assert path.read_text().splitlines() == official
    # ...and the same score as Table 4 of the paper.
    score, _ = run_scorer(ALL_GOLD, path)
    assert score == Score(65.2, 65.2, 65.2)


@needs_java_and_data
def test_save_run_creates_a_complete_folder(tmp_path):
    gold = load_gold(SE07_GOLD)
    predictions = {i: keys[0] for i, keys in list(gold.items())[:400]}  # abstain on 55
    result = save_run(
        "gold-copy", "semeval2007", predictions, SE07_GOLD,
        params={"note": "test"}, results_dir=tmp_path,
    )
    assert result.run_dir.parent == tmp_path
    assert result.run_dir.name.endswith("_gold-copy_semeval2007")
    assert sorted(p.name for p in result.run_dir.iterdir()) == [
        "config.json", "predictions.key", "score.txt",
    ]
    # 400 answers, all correct, out of 455 instances.
    assert result.score == Score(100.0, 87.9, 93.6)
    config = json.loads((result.run_dir / "config.json").read_text(encoding="utf-8"))
    assert config["system"] == "gold-copy"
    assert config["params"] == {"note": "test"}
    assert config["answered_instances"] == 400
    assert config["score"] == {"precision": 100.0, "recall": 87.9, "f1": 93.6}
    assert config["gold_path"].endswith("semeval2007/semeval2007.gold.key.txt")
    assert {"python", "nltk", "java", "git_commit"} <= set(config["versions"])


def _fake_run(results_dir, folder, system, dataset):
    run_dir = results_dir / folder
    run_dir.mkdir()
    (run_dir / "config.json").write_text(json.dumps({"system": system, "dataset": dataset}))
    return run_dir


def test_latest_run_takes_the_newest_run_of_exactly_that_system(tmp_path):
    _fake_run(tmp_path, "2026-11-01_100000_x_y", "x", "y")
    newest = _fake_run(tmp_path, "2026-11-02_100000_x_y", "x", "y")
    # Ends in "_x_y" too, but it is system "a_x": not a run of "x".
    _fake_run(tmp_path, "2026-11-03_100000_a_x_y", "a_x", "y")
    run = latest_run("x", "y", tmp_path)
    assert run["run_dir"] == newest and run["system"] == "x"
    with pytest.raises(FileNotFoundError):
        latest_run("x", "z", tmp_path)
