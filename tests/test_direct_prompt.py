"""Tests for the direct-prompt LLM baseline. No API calls: a stub LLM."""

from pathlib import Path

import pytest

from wsd_agent.corpus import load_corpus
from wsd_agent.direct_prompt import DirectPrompt, build_prompt, parse_answer
from wsd_agent.llm import LLMReply
from wsd_agent.wordnet import DEFAULT_DATA_DIR, candidates, load_wordnet

SE07 = (
    Path(__file__).resolve().parents[1]
    / "data/WSD_Evaluation_Framework/Evaluation_Datasets/semeval2007/semeval2007.data.xml"
)
needs_data = pytest.mark.skipif(
    not SE07.exists() or not (DEFAULT_DATA_DIR / "corpora/wordnet.zip").exists(),
    reason="dataset or WordNet not downloaded",
)


@pytest.mark.parametrize(
    "text, expected",
    [("5", 5), (" 5\n", 5), ("5.", 5), ("Sense 5", 5), ("sense 2", 2),
     ("7", None), ("0", None), ("", None), (None, None), ("2 or 5", None),
     ("The answer is 2", None)],
)
def test_parse_answer(text, expected):
    assert parse_answer(text, n_senses=6) == expected


class StubLLM:
    """Answers the prompts with the given texts, in order."""

    def __init__(self, *texts):
        self.texts = list(texts)
        self.prompts = []

    def generate_many(self, prompts, workers=1, on_reply=None):
        self.prompts.extend(prompts)
        return [LLMReply(text=t, attempts=1) for t in self.texts[: len(prompts)]]


@pytest.fixture(scope="module")
def wn():
    return load_wordnet()


@pytest.fixture(scope="module")
def dev():
    return list(load_corpus(SE07).instances())


@needs_data
def test_prompt_of_reported(wn, dev):
    reported = next(i for i in dev if i.id == "d000.s000.t002")
    prompt = build_prompt(reported, candidates(wn, reported.lemma, reported.pos))
    lines = prompt.splitlines()
    assert "six of our colleagues that was [reported] in the Sept. 8 issue" in lines[1]
    assert lines[2] == "Target word: report (verb)"
    assert lines[5].startswith("2. announce as the result of an investigation")
    assert len(lines) == 4 + 6 + 1  # header, 6 senses, final instruction
    assert lines[-1] == "Answer with the number of the sense only."


@needs_data
def test_predict(wn, dev):
    monosemous = next(i for i in dev if len(candidates(wn, i.lemma, i.pos)) == 1)
    refer, research, reported = dev[:3]  # 7, 2 and 6 candidates
    llm = StubLLM("1", "Sense 3", None)  # research has only 2 senses: 3 is invalid
    predictions, outcomes = DirectPrompt(llm, wn).predict([refer, monosemous, research, reported])

    assert len(llm.prompts) == 3  # the monosemous instance is not sent
    assert [o.status for o in outcomes] == ["llm", "monosemous", "invalid", "failed"]
    assert predictions == {
        refer.id: candidates(wn, "refer", "VERB")[0].key,
        monosemous.id: candidates(wn, monosemous.lemma, monosemous.pos)[0].key,
    }
