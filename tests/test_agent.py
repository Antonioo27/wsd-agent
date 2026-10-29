"""Tests for the hybrid agent's graph, on real dev-set instances, with a stub LLM."""

from pathlib import Path

import pytest

from wsd_agent.agent import HybridAgent, build_deepen_prompt, gather_evidence
from wsd_agent.corpus import load_corpus
from wsd_agent.gold import load_gold
from wsd_agent.lesk import load_stopwords
from wsd_agent.lesk_emb import DEFAULT_VECTORS, TermVectors
from wsd_agent.llm import LLMReply
from wsd_agent.tools import WSDTools
from wsd_agent.wordnet import DEFAULT_DATA_DIR, load_wordnet

FRAMEWORK = Path(__file__).resolve().parents[1] / "data/WSD_Evaluation_Framework"
SEMCOR = FRAMEWORK / "Training_Corpora/SemCor"
SE07 = FRAMEWORK / "Evaluation_Datasets/semeval2007/semeval2007.data.xml"

pytestmark = pytest.mark.skipif(
    not SEMCOR.exists() or not DEFAULT_VECTORS.exists()
    or not (DEFAULT_DATA_DIR / "corpora/wordnet.zip").exists(),
    reason="dataset, vectors or WordNet not downloaded",
)


class StubLLM:
    """Answers with a fixed text and records the prompts it receives."""

    def __init__(self, text):
        self.text = text
        self.prompts = []

    def generate(self, prompt):
        self.prompts.append(prompt)
        return LLMReply(text=self.text, attempts=1)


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
def by_id(dev):
    return {i.id: i for i in dev.instances()}


def test_agreement_is_accepted_without_deepening(tools, by_id):
    refer = by_id["d000.s000.t000"]  # fast answer 1 = MFS 1 = Lesk+emb 1
    fast, deep = StubLLM("1"), StubLLM("3")
    state = HybridAgent(tools, fast, deep).run(refer)
    assert (state["route"], state["final_answer"]) == ("accepted", 1)
    assert deep.prompts == []


def test_disagreement_is_deepened(tools, by_id):
    note = by_id["d000.s006.t000"]  # MFS 1, Lesk+emb 1; a fast answer of 2 disagrees
    fast, deep = StubLLM("2"), StubLLM("1")
    state = HybridAgent(tools, fast, deep).run(note)
    assert (state["fast_answer"], state["deep_answer"]) == (2, 1)
    assert (state["route"], state["final_answer"]) == ("deepened", 1)
    assert len(deep.prompts) == 1


def test_invalid_deepened_answer_keeps_the_fast_one(tools, by_id):
    note = by_id["d000.s006.t000"]
    state = HybridAgent(tools, StubLLM("2"), StubLLM("Sense 1 or 2")).run(note)
    assert (state["route"], state["final_answer"]) == ("fallback", 2)


def test_monosemous_instances_skip_the_llm(tools, dev):
    one = next(i for i in dev.instances() if len(tools.senses(i)) == 1)
    fast = StubLLM("1")
    predictions, states = HybridAgent(tools, fast, StubLLM("1")).predict([one])
    assert states[0]["route"] == "monosemous"
    assert predictions == {one.id: tools.senses(one)[0].key}
    assert fast.prompts == []


def test_deepen_prompt_of_note(tools, by_id):
    note = by_id["d000.s006.t000"]
    senses = tools.senses(note)
    evidence = gather_evidence(tools, note, senses)
    assert (evidence.mfs_vote, evidence.lesk_emb_vote) == (1, 1)
    lines = build_deepen_prompt(note, senses, evidence).splitlines()
    assert lines[1].startswith("Sentence: You did not [note] that the homeless people")
    assert "weigh it, do not just follow the majority" in lines[9]  # after 4 senses and a blank
    assert "(a) Annotated occurrences in SemCor (106 in total):" in lines
    assert any(line.startswith("1. example:") and "synonyms: observe, mention, remark" in line
               for line in lines)
    assert lines[-1].endswith("Answer with the number of the sense only.")
