"""Tests for the agent's tools, on real dev-set instances (skipped without the data)."""

from pathlib import Path

import pytest

from wsd_agent.corpus import Instance, Sentence, Token, load_corpus
from wsd_agent.gold import load_gold
from wsd_agent.lesk import load_stopwords
from wsd_agent.lesk_emb import DEFAULT_VECTORS, TermVectors
from wsd_agent.tools import (
    MAX_EXAMPLE_WORDS,
    SenseEmbScore,
    SenseFrequency,
    WSDTools,
    _mark,
    format_emb_similarity,
    format_frequency,
    langchain_tools,
)
from wsd_agent.wordnet import DEFAULT_DATA_DIR, load_wordnet

FRAMEWORK = Path(__file__).resolve().parents[1] / "data/WSD_Evaluation_Framework"
SEMCOR = FRAMEWORK / "Training_Corpora/SemCor"
SE07 = FRAMEWORK / "Evaluation_Datasets/semeval2007/semeval2007.data.xml"

needs_data = pytest.mark.skipif(
    not SEMCOR.exists() or not DEFAULT_VECTORS.exists()
    or not (DEFAULT_DATA_DIR / "corpora/wordnet.zip").exists(),
    reason="dataset, vectors or WordNet not downloaded",
)


@pytest.fixture(scope="module")
def dev():
    return load_corpus(SE07)


@pytest.fixture(scope="module")
def tools(dev):
    return WSDTools(
        load_wordnet(), dev, load_corpus(SEMCOR / "semcor.data.xml"),
        load_gold(SEMCOR / "semcor.gold.key.txt"), load_stopwords(), TermVectors.load(),
    )


@pytest.fixture(scope="module")
def reported(dev):
    return next(i for i in dev.instances() if i.id == "d000.s000.t002")


@needs_data
def test_frequency_of_reported(tools, reported):
    counts = [r.count for r in tools.sense_frequency(reported)]
    assert counts == [64, 52, 12, 5, 1, 1]  # the most frequent sense (1) is not the gold (2)


@needs_data
def test_lesk_finds_research_in_sense_2(tools, reported):
    words = [r.words for r in tools.lesk_overlap(reported)]
    assert words == [(), ("research",), (), (), (), ()]


@needs_data
def test_lesk_emb_prefers_sense_2(tools, reported):
    rows = tools.lesk_emb_scores(reported)
    best = max(rows, key=lambda r: r.score)
    assert best.sense_number == 2
    assert best.score == pytest.approx(0.5 * best.similarity + 0.5 * best.probability)


@needs_data
def test_semcor_examples_mark_the_target(tools, reported):
    examples = tools.semcor_examples(reported, 2)
    assert len(examples) == 2
    assert examples[0].startswith("In February 1801 , Oersted did manage to experiment")
    assert "[reported]" in examples[0]


@needs_data
def test_related_senses(tools, reported):
    related = tools.related_senses(reported, 2)
    assert related.synonyms == ()
    assert related.hypernyms == (("announce, denote", "make known; make an announcement"),)


@needs_data
def test_related_senses_are_sorted(tools, dev):
    # NLTK's order of a synset's pointers changes with every Python process.
    woman = next(i for i in dev.instances() if i.id == "d000.s024.t006")
    related = tools.related_senses(woman, 1)
    assert [words for words, _ in related.hypernyms] == ["adult, grownup", "female, female person"]


@needs_data
def test_langchain_tools(tools, reported):
    by_name = {t.name: t for t in langchain_tools(tools)}
    assert list(by_name) == ["sense_frequency", "lesk_overlap", "lesk_emb_scores",
                             "semcor_examples", "related_senses"]
    # The instance comes from the graph state: the LLM sees only the sense.
    schema = lambda name: by_name[name].tool_call_schema.model_json_schema()["properties"]  # noqa: E731
    assert schema("sense_frequency") == {}
    assert list(schema("semcor_examples")) == ["sense"]
    assert by_name["lesk_overlap"].invoke({"instance": reported}).splitlines()[2] == "2: research"
    # A sense that does not exist is reported to the LLM, not raised.
    assert by_name["related_senses"].invoke({"sense": 9, "instance": reported}) == (
        "sense 9 does not exist: the senses are 1-6"
    )


def test_frequency_of_an_unseen_word():
    rows = [SenseFrequency(1, 0), SenseFrequency(2, 0)]
    assert format_frequency(rows) == "The word never occurs with these senses in SemCor."


def test_long_examples_are_cut_around_the_target():
    words = [f"w{i}" for i in range(100)]
    sentence = Sentence("s", tuple(Token(w, w, "NOUN") for w in words))
    text = _mark(Instance("t", "w70", "NOUN", "w70", 70, sentence))
    assert text.startswith("... w50 ") and text.endswith(" w89 ...")
    assert "[w70]" in text and len(text.split()) == MAX_EXAMPLE_WORDS + 2


def test_format_emb_similarity_hides_frequency():
    out = format_emb_similarity([SenseEmbScore(1, 0.500, 0.250, 0.750)])
    assert "frequency" not in out.lower()
    assert out.splitlines()[1] == "1: 0.250"


@needs_data
def test_surrounding_sentences_and_similarity_only_tools(tools, dev, reported):
    prev_first, next_first = tools.surrounding_sentences(reported)
    assert prev_first is None
    assert next_first == dev.documents[0].sentences[1].text

    note = next(i for i in dev.instances() if i.id == "d000.s006.t000")
    prev_mid, next_mid = tools.surrounding_sentences(note)
    assert prev_mid == dev.documents[0].sentences[5].text
    assert next_mid == dev.documents[0].sentences[7].text

    last_sent = dev.documents[0].sentences[-1]
    prev_last, next_last = tools.surrounding_sentences(Instance("end", "w", "NOUN", "w", 0, last_sent))
    assert prev_last == dev.documents[0].sentences[-2].text
    assert next_last is None

    by_name = {t.name: t for t in langchain_tools(tools, similarity_only=True)}
    assert list(by_name) == [
        "sense_frequency", "lesk_overlap", "lesk_emb_similarity",
        "semcor_examples", "related_senses",
    ]
    sim_out = by_name["lesk_emb_similarity"].invoke({"instance": reported})
    assert "frequency" not in sim_out.lower()
    assert sim_out.splitlines()[2].startswith("2: ")
