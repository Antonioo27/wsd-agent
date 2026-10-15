"""Tests for the `.gold.key.txt` loader."""

from collections import Counter
from pathlib import Path

import pytest

from wsd_agent.corpus import load_corpus
from wsd_agent.gold import load_gold

EVAL_DIR = (
    Path(__file__).resolve().parents[1]
    / "data/WSD_Evaluation_Framework/Evaluation_Datasets"
)
DATASETS = ["senseval2", "senseval3", "semeval2007", "semeval2013", "semeval2015", "ALL"]


def write(tmp_path, text):
    path = tmp_path / "tiny.gold.key.txt"
    path.write_text(text, encoding="utf-8")
    return path


def test_single_and_multiple_keys(tmp_path):
    gold = load_gold(
        write(tmp_path, "d0.s0.t0 bank%1:14:00::\nd0.s0.t1 a%2:29:01:: a%2:29:03::\n")
    )
    assert gold == {
        "d0.s0.t0": ("bank%1:14:00::",),
        "d0.s0.t1": ("a%2:29:01::", "a%2:29:03::"),
    }
    assert list(gold) == ["d0.s0.t0", "d0.s0.t1"]  # file order is kept


def test_windows_line_endings_are_accepted(tmp_path):
    assert load_gold(write(tmp_path, "d0.s0.t0 bank%1:14:00::\r\n")) == {
        "d0.s0.t0": ("bank%1:14:00::",)
    }


@pytest.mark.parametrize(
    "line",
    [
        "d0.s0.t0",  # id without keys
        "d0.s0.t0\tbank%1:14:00::",  # tab instead of space
        "d0.s0.t0  bank%1:14:00::",  # double space
    ],
)
def test_malformed_lines_are_rejected(tmp_path, line):
    with pytest.raises(ValueError, match="malformed line"):
        load_gold(write(tmp_path, line + "\n"))


def test_duplicate_ids_are_rejected(tmp_path):
    with pytest.raises(ValueError, match="duplicate instance id"):
        load_gold(write(tmp_path, "d0.s0.t0 a%1:00:00::\nd0.s0.t0 b%1:00:00::\n"))


# Tests on the real dataset; skipped when data/ has not been downloaded.
# Expected values come from docs/DATA_NOTES.md (sections 4 and 5).


def paths(name):
    folder = EVAL_DIR / name
    return folder / f"{name}.data.xml", folder / f"{name}.gold.key.txt"


@pytest.mark.parametrize("name", DATASETS)
def test_gold_matches_xml_instances(name):
    xml_path, gold_path = paths(name)
    if not gold_path.exists():
        pytest.skip("dataset not downloaded")
    gold = load_gold(gold_path)
    instance_ids = [i.id for i in load_corpus(xml_path).instances()]
    # Same ids, same order, no missing or extra instances.
    assert list(gold) == instance_ids


@pytest.mark.skipif(not paths("ALL")[1].exists(), reason="dataset not downloaded")
def test_all_gold_statistics():
    gold = load_gold(paths("ALL")[1])
    assert len(gold) == 7253
    assert sum(len(keys) > 1 for keys in gold.values()) == 340
    assert max(len(keys) for keys in gold.values()) == 3
    assert gold["senseval2.d000.s000.t000"] == ("art%1:09:00::",)


@pytest.mark.skipif(
    not paths("semeval2007")[1].exists(), reason="dataset not downloaded"
)
def test_semeval2007_gold():
    gold = load_gold(paths("semeval2007")[1])
    assert len(gold) == 455
    assert gold["d000.s000.t002"] == ("report%2:32:04::",)
    assert gold["d000.s007.t000"] == ("suffer%2:29:01::", "suffer%2:29:03::")
    assert Counter(len(k) for k in gold.values()) == {1: 451, 2: 4}
