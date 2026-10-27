"""Tests for Simplified Lesk (skipped when WordNet or the stopwords are missing)."""

from pathlib import Path

import pytest

from wsd_agent.corpus import Instance, Sentence, Token, load_corpus
from wsd_agent.lesk import SimplifiedLesk, load_stopwords
from wsd_agent.wordnet import DEFAULT_DATA_DIR, load_wordnet

SE07 = (
    Path(__file__).resolve().parents[1]
    / "data/WSD_Evaluation_Framework/Evaluation_Datasets/semeval2007/semeval2007.data.xml"
)

pytestmark = pytest.mark.skipif(
    not (DEFAULT_DATA_DIR / "corpora/wordnet.zip").exists()
    or not (DEFAULT_DATA_DIR / "corpora/stopwords.zip").exists(),
    reason="WordNet or stopwords not downloaded",
)


@pytest.fixture(scope="module")
def lesk():
    return SimplifiedLesk(load_wordnet(), load_stopwords())


def make_instance(words, target_index):
    """Build an instance from (text, lemma, pos) triples."""
    tokens = tuple(
        Token(text, lemma, pos, "t" if i == target_index else None)
        for i, (text, lemma, pos) in enumerate(words)
    )
    text, lemma, pos = words[target_index]
    return Instance("t", lemma, pos, text, target_index, Sentence("s", tokens))


# The example of the course slides, lemmas and PoS written by hand.
BANK_SENTENCE = [
    ("The", "the", "DET"), ("bank", "bank", "NOUN"), ("can", "can", "VERB"),
    ("guarantee", "guarantee", "VERB"), ("deposits", "deposit", "NOUN"),
    ("will", "will", "VERB"), ("eventually", "eventually", "ADV"),
    ("cover", "cover", "VERB"), ("future", "future", "ADJ"), ("tuition", "tuition", "NOUN"),
    ("costs", "cost", "NOUN"), ("because", "because", "ADP"), ("it", "it", "PRON"),
    ("invests", "invest", "VERB"), ("in", "in", "ADP"),
    ("adjustable-rate", "adjustable-rate", "ADJ"), ("mortgage", "mortgage", "NOUN"),
    ("securities", "security", "NOUN"), (".", ".", "."),
]


def test_stopwords():
    stopwords = load_stopwords()
    assert len(stopwords) == 198
    assert {"the", "be", "have", "can", "will"} <= stopwords


def test_context_keeps_content_lemmas_only(lesk):
    bank = make_instance(BANK_SENTENCE, 1)
    # No target word, no DET/ADP/PRON tokens, no stopwords ("can", "will").
    assert lesk.context(bank) == {
        "guarantee", "deposit", "eventually", "cover", "future", "tuition",
        "cost", "invest", "adjustable-rate", "mortgage", "security",
    }


def test_signature_uses_base_forms(lesk):
    bank = make_instance(BANK_SENTENCE, 1)
    financial = lesk.scores(bank)[1].candidate
    signature = lesk.signature(financial)
    # "deposits" in the definition matches "deposit"; stopwords are removed.
    assert {"deposit", "deposits", "mortgage", "financial"} <= signature
    assert not {"a", "the", "that", "and"} & signature


def test_bank_example_of_the_slides(lesk):
    bank = make_instance(BANK_SENTENCE, 1)
    overlaps = {s.candidate.sense_number: s.overlap for s in lesk.scores(bank)}
    assert overlaps[2] == {"deposit", "mortgage"}  # financial institution
    assert overlaps[5] == {"future"}  # supply held in reserve for future use
    assert all(not overlaps[n] for n in overlaps if n not in (2, 5))
    assert lesk.sense_for(bank) == "bank%1:14:00::"


@pytest.mark.skipif(not SE07.exists(), reason="dataset not downloaded")
def test_reported_example_of_the_dev_set(lesk):
    referred, research, reported = list(load_corpus(SE07).instances())[:3]
    scores = lesk.scores(reported)
    # Only sense #2 shares a word: its example "... advances in their research".
    assert [len(s.overlap) for s in scores] == [0, 1, 0, 0, 0, 0]
    assert scores[1].overlap == {"research"}
    # "reported" appears in the examples of several senses: it must not count.
    assert all("report" not in s.overlap for s in scores)
    assert lesk.sense_for(reported) == "report%2:32:04::"
    # No overlap at all: the WordNet first sense is the answer.
    assert all(not s.overlap for s in lesk.scores(referred))
    assert lesk.sense_for(referred) == "refer%2:32:01::"


def test_ties_go_to_the_earlier_wordnet_sense(lesk):
    # "deposits" matches sense #2, "future" matches sense #5: one word each.
    words = [("bank", "bank", "NOUN"), ("deposits", "deposit", "NOUN"),
             ("future", "future", "ADJ")]
    instance = make_instance(words, 0)
    overlaps = [len(s.overlap) for s in lesk.scores(instance)]
    assert overlaps[1] == overlaps[4] == 1  # sense #2 and sense #5
    assert lesk.sense_for(instance) == "bank%1:14:00::"


# --- Extended Lesk ----------------------------------------------------------


@pytest.fixture(scope="module")
def idf():
    from wsd_agent.lesk import gloss_idf

    return gloss_idf(load_wordnet(), load_stopwords())


def test_gloss_idf_weights_rare_words_more(idf):
    assert round(idf["mortgage"], 2) == 8.34
    assert round(idf["make"], 2) == 3.32
    assert idf["mortgage"] > idf["deposit"] > idf["person"] > idf["make"]


def test_extended_signature_adds_hypernyms_and_hyponyms():
    from wsd_agent.lesk import ExtendedLesk

    wn = load_wordnet()
    simple, extended = SimplifiedLesk(wn, load_stopwords()), ExtendedLesk(wn, load_stopwords())
    bank = make_instance(BANK_SENTENCE, 1)
    financial = simple.scores(bank)[1].candidate
    assert len(simple.signature(financial)) == 21
    assert len(extended.signature(financial)) == 104
    # "loan" comes from a hyponym: commercial bank "... accepts demand deposits and makes loans".
    assert "loan" not in simple.signature(financial)
    assert "loan" in extended.signature(financial)
    assert simple.signature(financial) <= extended.signature(financial)


def test_extended_lesk_abstains_without_overlap():
    from wsd_agent.lesk import ExtendedLesk

    extended = ExtendedLesk(load_wordnet(), load_stopwords())
    # No content word in common with any sense of a polysemous word: no answer.
    words = [("bank", "bank", "NOUN"), ("xyzzy", "xyzzy", "NOUN")]
    assert extended.sense_for(make_instance(words, 0)) is None
    # A single candidate is still answered ("clothes" has one sense).
    words = [("clothes", "clothes", "NOUN"), ("xyzzy", "xyzzy", "NOUN")]
    assert extended.sense_for(make_instance(words, 0)) == "clothes%1:06:00::"


def test_idf_scores_are_sums_of_weights(idf):
    from wsd_agent.lesk import ExtendedLesk

    extended = ExtendedLesk(load_wordnet(), load_stopwords(), idf)
    scores = extended.scores(make_instance(BANK_SENTENCE, 1))
    for s in scores:
        assert s.score == pytest.approx(sum(idf[w] for w in s.overlap))


@pytest.mark.skipif(not SE07.exists(), reason="dataset not downloaded")
def test_extended_lesk_on_the_dev_set(idf, tmp_path):
    import shutil

    from wsd_agent.lesk import ExtendedLesk
    from wsd_agent.predictions import Score, run_scorer, write_predictions

    if shutil.which("java") is None:
        pytest.skip("Java not available")
    wn, stopwords = load_wordnet(), load_stopwords()
    instances = list(load_corpus(SE07).instances())
    gold = SE07.with_name("semeval2007.gold.key.txt")
    for system, expected in [
        (ExtendedLesk(wn, stopwords), Score(41.6, 28.1, 33.6)),
        (ExtendedLesk(wn, stopwords, idf), Score(40.3, 27.3, 32.5)),
    ]:
        predictions = system.predict(instances)
        assert len(predictions) == 308  # 147 abstentions
        write_predictions(predictions, tmp_path / "p.key")
        assert run_scorer(gold, tmp_path / "p.key")[0] == expected
