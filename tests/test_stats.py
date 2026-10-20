"""Tests for the dataset statistics, against Raganato et al. (2017), Tables 1 and 3."""

from pathlib import Path

import pytest

from wsd_agent.corpus import load_corpus
from wsd_agent.gold import load_gold
from wsd_agent.stats import compute_stats, polysemy_bin
from wsd_agent.wordnet import DEFAULT_DATA_DIR, load_wordnet

FRAMEWORK = Path(__file__).resolve().parents[1] / "data/WSD_Evaluation_Framework"


def paths(name):
    if name == "SemCor":
        folder = FRAMEWORK / "Training_Corpora/SemCor"
        return folder / "semcor.data.xml", folder / "semcor.gold.key.txt"
    folder = FRAMEWORK / "Evaluation_Datasets" / name
    return folder / f"{name}.data.xml", folder / f"{name}.gold.key.txt"


def stats_for(name):
    xml, gold = paths(name)
    if not xml.exists() or not (DEFAULT_DATA_DIR / "corpora/wordnet.zip").exists():
        pytest.skip("dataset or WordNet not downloaded")
    return compute_stats(name, load_corpus(xml), load_gold(gold), load_wordnet())


@pytest.mark.parametrize(
    "n, label",
    [(1, "1"), (2, "2-3"), (3, "2-3"), (4, "4-7"), (7, "4-7"), (8, "8-15"),
     (15, "8-15"), (16, "16+"), (59, "16+")],
)
def test_polysemy_bin(n, label):
    assert polysemy_bin(n) == label


def test_polysemy_bin_rejects_zero():
    with pytest.raises(ValueError):
        polysemy_bin(0)


# Table 1: docs, sentences, tokens, annotations, sense types, word types, ambiguity.
TABLE_1 = {
    "senseval2": (3, 242, 5766, 2282, 1335, 1093, 5.4),
    "senseval3": (3, 352, 5541, 1850, 1167, 977, 6.8),
    "semeval2007": (3, 135, 3201, 455, 375, 330, 8.5),
    "semeval2013": (13, 306, 8391, 1644, 827, 751, 4.9),
    "semeval2015": (4, 138, 2604, 1022, 659, 512, 5.5),
    "SemCor": (352, 37176, 802443, 226036, 33362, 22436, 6.8),
}


@pytest.mark.parametrize("name", list(TABLE_1))
def test_table_1_of_the_paper(name):
    s = stats_for(name)
    docs, sentences, tokens, annotations, sense_types, word_types, ambiguity = TABLE_1[name]
    assert (s.documents, s.sentences, s.tokens, s.instances) == (
        docs, sentences, tokens, annotations,
    )
    assert (s.sense_types, s.word_types) == (sense_types, word_types)
    assert round(s.ambiguity, 1) == ambiguity


def test_table_3_of_the_paper():
    s = stats_for("ALL")
    assert s.instances_by_pos == {"NOUN": 4300, "VERB": 1652, "ADJ": 955, "ADV": 346}
    assert {pos: round(a, 1) for pos, a in s.ambiguity_by_pos.items()} == {
        "NOUN": 4.8, "VERB": 10.4, "ADJ": 3.8, "ADV": 3.1,
    }
    assert round(s.ambiguity, 1) == 5.8


def test_all_polysemy_and_monosemous():
    s = stats_for("ALL")
    assert s.monosemous == 1316
    assert s.max_candidates == 59
    assert sum(s.polysemy_bins.values()) == s.instances
    assert s.multi_gold == 340
