"""Tests for the `.data.xml` loader."""

from collections import Counter
from pathlib import Path

import pytest

from wsd_agent.corpus import load_corpus

EVAL_DIR = (
    Path(__file__).resolve().parents[1]
    / "data/WSD_Evaluation_Framework/Evaluation_Datasets"
)

TINY_XML = """<?xml version="1.0" encoding="UTF-8" ?>
<corpus lang="en" source="tiny">
<text id="d000">
<sentence id="d000.s000">
<wf lemma="the" pos="DET">The</wf>
<instance id="d000.s000.t000" lemma="bank" pos="NOUN">bank</instance>
<instance id="d000.s000.t001" lemma="point_out" pos="VERB">pointed out</instance>
<wf lemma="." pos=".">.</wf>
</sentence>
<sentence id="d000.s001">
<wf lemma="it" pos="PRON">It</wf>
<instance id="d000.s001.t000" lemma="rain" pos="VERB">rained</instance>
</sentence>
</text>
</corpus>
"""


@pytest.fixture
def tiny_corpus(tmp_path):
    path = tmp_path / "tiny.data.xml"
    path.write_text(TINY_XML, encoding="utf-8")
    return load_corpus(path)


def test_structure(tiny_corpus):
    assert tiny_corpus.source == "tiny"
    assert [d.id for d in tiny_corpus.documents] == ["d000"]
    assert [s.id for s in tiny_corpus.sentences()] == ["d000.s000", "d000.s001"]


def test_tokens_keep_order_and_attributes(tiny_corpus):
    first = next(tiny_corpus.sentences())
    assert [t.text for t in first.tokens] == ["The", "bank", "pointed out", "."]
    assert first.text == "The bank pointed out ."
    assert first.tokens[0].is_instance is False
    assert first.tokens[1].instance_id == "d000.s000.t000"


def test_instances_point_back_to_their_sentence(tiny_corpus):
    instances = list(tiny_corpus.instances())
    assert [i.id for i in instances] == [
        "d000.s000.t000",
        "d000.s000.t001",
        "d000.s001.t000",
    ]
    multiword = instances[1]
    assert (multiword.lemma, multiword.pos, multiword.text) == (
        "point_out",
        "VERB",
        "pointed out",
    )
    assert multiword.index == 2
    assert multiword.sentence.tokens[multiword.index].text == "pointed out"


def test_unexpected_element_is_rejected(tmp_path):
    path = tmp_path / "bad.data.xml"
    path.write_text(
        '<corpus><text id="d0"><sentence id="d0.s0"><foo/></sentence></text></corpus>',
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="unexpected element <foo>"):
        load_corpus(path)


# Tests on the real dataset; skipped when data/ has not been downloaded.
# Expected values come from docs/DATA_NOTES.md (and Table 1 of the paper).

SEMEVAL2007 = EVAL_DIR / "semeval2007/semeval2007.data.xml"
ALL = EVAL_DIR / "ALL/ALL.data.xml"


@pytest.mark.skipif(not SEMEVAL2007.exists(), reason="dataset not downloaded")
def test_semeval2007_counts_and_first_sentence():
    corpus = load_corpus(SEMEVAL2007)
    instances = list(corpus.instances())
    assert len(corpus.documents) == 3
    assert len(list(corpus.sentences())) == 135
    assert len(instances) == 455
    assert Counter(i.pos for i in instances) == {"VERB": 296, "NOUN": 159}

    reported = instances[2]
    assert (reported.id, reported.lemma, reported.pos, reported.text) == (
        "d000.s000.t002",
        "report",
        "VERB",
        "reported",
    )
    assert reported.sentence.text.startswith("Your Oct. 6 editorial")


@pytest.mark.skipif(not ALL.exists(), reason="dataset not downloaded")
def test_all_counts():
    corpus = load_corpus(ALL)
    instances = list(corpus.instances())
    assert len(corpus.documents) == 26
    assert len(list(corpus.sentences())) == 1173
    assert len(instances) == 7253
    assert sum(len(s.tokens) for s in corpus.sentences()) == 25503
    assert Counter(i.pos for i in instances) == {
        "NOUN": 4300,
        "VERB": 1652,
        "ADJ": 955,
        "ADV": 346,
    }
    assert instances[0].id == "senseval2.d000.s000.t000"
