"""Tests for the WordNet candidates (skipped when WordNet is not downloaded)."""

from pathlib import Path

import pytest

from wsd_agent.corpus import load_corpus
from wsd_agent.wordnet import DEFAULT_DATA_DIR, candidates, load_wordnet

ROOT = Path(__file__).resolve().parents[1]
FRAMEWORK = ROOT / "data/WSD_Evaluation_Framework"
CANDIDATES_FILE = FRAMEWORK / "Data_Validation/candidatesWN30.txt"
ALL_XML = FRAMEWORK / "Evaluation_Datasets/ALL/ALL.data.xml"

pytestmark = pytest.mark.skipif(
    not (DEFAULT_DATA_DIR / "corpora/wordnet.zip").exists(),
    reason="WordNet not downloaded",
)


@pytest.fixture(scope="module")
def wn():
    return load_wordnet()


def keys(wn, lemma, pos):
    return [c.key for c in candidates(wn, lemma, pos)]


def test_version_is_3_0(wn):
    assert wn.get_version() == "3.0"


def test_report_verb(wn):
    result = candidates(wn, "report", "VERB")
    assert [c.key for c in result] == [
        "report%2:32:00::",
        "report%2:32:04::",
        "report%2:32:03::",
        "report%2:32:01::",
        "report%2:32:13::",
        "report%2:32:02::",
    ]
    second = result[1]
    assert second.synset == "report.v.02"
    assert second.sense_number == 2
    assert second.definition.startswith("announce as the result of an investigation")
    assert "The team reported significant advances in their research" in second.examples
    assert result[0].lemma_names == ("report", "describe", "account")


def test_adjective_satellites_are_included(wn):
    # All four senses of "peculiar" are satellites (%5); they must not be lost.
    assert keys(wn, "peculiar", "ADJ") == [
        "peculiar%5:00:00:strange:00",
        "peculiar%5:00:00:specific:00",
        "peculiar%5:00:00:unusual:00",
        "peculiar%5:00:00:characteristic:00",
    ]


def test_reduced_forms_add_no_candidates(wn):
    # "clothes" has one sense; senses of "cloth" must not be added.
    assert keys(wn, "clothes", "NOUN") == ["clothes%1:06:00::"]


def test_no_duplicate_keys(wn):
    # "abcs" and its reduced form "abc" lead to the same synset.
    assert keys(wn, "abcs", "NOUN") == ["abcs%1:09:00::"]


def test_one_key_per_synset_with_capitalised_variants(wn):
    # earth.n.01 contains both "Earth" and "earth"; only earth%1:17:00:: is a
    # real sense key, earth%1:17:02:: is not in WordNet's index.sense.
    result = keys(wn, "earth", "NOUN")
    assert len(result) == 7
    assert result[0] == "earth%1:17:00::"
    assert "earth%1:17:02::" not in result


def test_capitalised_words_are_found(wn):
    assert keys(wn, "english", "ADJ") == ["english%3:01:00::", "english%3:01:01::"]


def test_unknown_lemma_has_no_candidates(wn):
    assert candidates(wn, "notawordatall", "NOUN") == []


def test_unsupported_pos_is_rejected(wn):
    with pytest.raises(ValueError, match="unsupported PoS"):
        candidates(wn, "the", "DET")


@pytest.mark.skipif(not ALL_XML.exists(), reason="dataset not downloaded")
def test_same_candidates_as_official_file_on_all(wn):
    official = {}
    for line in CANDIDATES_FILE.read_text(encoding="utf-8").splitlines():
        lemma, wn_pos, *sense_keys = line.split("\t")
        official[(lemma, wn_pos)] = sense_keys
    to_wn = {"NOUN": "n", "VERB": "v", "ADJ": "a", "ADV": "r"}
    pairs = {(i.lemma, i.pos) for i in load_corpus(ALL_XML).instances()}
    assert len(pairs) == 2808
    different = [
        (lemma, pos)
        for lemma, pos in pairs
        if keys(wn, lemma, pos) != official[(lemma, to_wn[pos])]
    ]
    assert different == []
