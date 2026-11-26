"""Tests for the hybrid agent's graphs, on real dev-set instances, with stub LLMs."""

from pathlib import Path

import pytest
from langchain_core.exceptions import ModelInvalidRequestError
from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from pydantic import Field

from wsd_agent.agent import (
    AGENT_INSTRUCTIONS,
    LAST_TURN,
    MAX_TOOL_CALLS,
    TOOL_NAMES,
    V3_TOOL_NAMES,
    HybridAgent,
    ReActAgent,
    agent_instructions,
    build_agent_prompt,
    build_deepen_prompt,
    build_v3_prompt,
    gather_evidence,
    v3_instructions,
)
from wsd_agent.corpus import load_corpus
from wsd_agent.direct_prompt import build_prompt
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


# Version 2: the ReAct loop.

class ScriptedChat(FakeMessagesListChatModel):
    """Replies with the given messages in order; records the tool_choice of each turn."""

    tool_choices: list = Field(default_factory=list)
    bound_tools: list = Field(default_factory=list)
    error: Exception | None = None

    def bind_tools(self, tools, tool_choice=None, **kwargs):
        self.bound_tools.append([t.name for t in tools])
        return self.bind(tool_choice=tool_choice)

    def _generate(self, messages, stop=None, run_manager=None, **kwargs):
        self.tool_choices.append(kwargs.get("tool_choice", "no tools"))
        if self.error:
            raise self.error
        return super()._generate(messages, stop, run_manager, **kwargs)


def call(name, n, **args):
    return AIMessage("", tool_calls=[{"name": name, "args": args, "id": f"call-{n}"}])


def test_react_loop_calls_tools_then_answers(tools, by_id):
    note = by_id["d000.s006.t000"]  # MFS 1, Lesk+emb 1; a fast answer of 2 disagrees
    chat = ScriptedChat(responses=[call("sense_frequency", 1), call("semcor_examples", 2, sense=3),
                                   AIMessage("1")])
    deep = StubLLM("3")
    state = ReActAgent(tools, StubLLM("2"), deep, chat).run(note)
    assert (state["route"], state["agent_status"], state["final_answer"]) == ("agent", "answered", 1)
    assert chat.tool_choices == ["any", None, None]  # a tool is required at the first turn only
    results = [m for m in state["messages"] if isinstance(m, ToolMessage)]
    assert results[0].content.startswith("Annotated occurrences in SemCor (106 in total):")
    assert results[1].content.startswith("SemCor sentences with sense 3:")
    assert deep.prompts == []


def test_tools_are_switched_off_after_the_last_call(tools, by_id):
    note = by_id["d000.s006.t000"]
    calls = [call("related_senses", n, sense=n) for n in range(1, MAX_TOOL_CALLS + 1)]
    chat = ScriptedChat(responses=[*calls, AIMessage("2")])
    state = ReActAgent(tools, StubLLM("2"), StubLLM("3"), chat).run(note)
    # The API ignores tool_choice="none": the last turn has no tools at all.
    assert chat.tool_choices == ["any", None, None, None, "no tools"]
    assert state["messages"][-2] == HumanMessage(LAST_TURN, id=state["messages"][-2].id)
    assert (state["route"], state["final_answer"]) == ("agent", 2)


def test_a_tool_call_at_the_last_turn_ends_the_loop(tools, by_id):
    note = by_id["d000.s006.t000"]
    calls = [call("related_senses", n, sense=1) for n in range(1, MAX_TOOL_CALLS + 2)]
    chat = ScriptedChat(responses=calls)
    state = ReActAgent(tools, StubLLM("2"), StubLLM("3"), chat).run(note)
    assert len(chat.tool_choices) == MAX_TOOL_CALLS + 1  # the fifth call is not run
    assert (state["agent_status"], state["route"], state["final_answer"]) == ("invalid", "no-evidence", 3)


def test_cut_turn_falls_back_to_the_direct_prompt(tools, by_id):
    note = by_id["d000.s006.t000"]
    cut = AIMessage("", response_metadata={"finish_reason": "MAX_TOKENS"})
    deep = StubLLM("3")
    state = ReActAgent(tools, StubLLM("2"), deep, ScriptedChat(responses=[call("lesk_overlap", 1), cut])).run(note)
    assert (state["agent_status"], state["route"], state["final_answer"]) == ("cut", "no-evidence", 3)
    assert deep.prompts == [build_prompt(note, tools.senses(note))]  # no evidence in it


def test_invalid_answers_keep_the_fast_one(tools, by_id):
    note = by_id["d000.s006.t000"]
    chat = ScriptedChat(responses=[call("lesk_overlap", 1), AIMessage("Sense 1 or 2")])
    state = ReActAgent(tools, StubLLM("2"), StubLLM("maybe 3"), chat).run(note)
    assert (state["agent_status"], state["route"], state["final_answer"]) == ("invalid", "fallback", 2)


def test_api_errors_fall_back_but_wrong_requests_raise(tools, by_id):
    note = by_id["d000.s006.t000"]
    chat = ScriptedChat(responses=[AIMessage("1")], error=RuntimeError("503 UNAVAILABLE"))
    state = ReActAgent(tools, StubLLM("2"), StubLLM("3"), chat).run(note)
    assert (state["agent_status"], state["route"], state["final_answer"]) == ("error", "no-evidence", 3)
    assert state["agent_error"] == "RuntimeError: 503 UNAVAILABLE"
    chat = ScriptedChat(responses=[AIMessage("1")], error=ModelInvalidRequestError("400"))
    with pytest.raises(ModelInvalidRequestError):
        ReActAgent(tools, StubLLM("2"), StubLLM("3"), chat).run(note)


def test_agreement_skips_the_loop(tools, by_id):
    refer = by_id["d000.s000.t000"]  # fast answer 1 = MFS 1 = Lesk+emb 1
    chat = ScriptedChat(responses=[AIMessage("3")])
    state = ReActAgent(tools, StubLLM("1"), StubLLM("3"), chat).run(refer)
    assert (state["route"], state["final_answer"]) == ("accepted", 1)
    assert chat.tool_choices == []


def test_agent_prompt_of_note(tools, by_id):
    note = by_id["d000.s006.t000"]
    lines = build_agent_prompt(note, tools.senses(note)).splitlines()
    assert lines[1].startswith("Sentence: You did not [note] that the homeless people")
    assert lines[9].startswith("You can call tools")  # after 4 senses and a blank line
    assert lines[-1] == ("You can call at most 4 tools. "
                         "When you are done, answer with the number of the sense only.")


# Ablation of the loop's tools (D-025).

def test_instructions_without_ablation_are_the_prompt_of_the_v2_runs():
    # Copied from the prompt of the runs (D-020): a single changed character would
    # change every cache key of the loop, and a replay would send the requests again.
    assert AGENT_INSTRUCTIONS == agent_instructions() == [
        "You can call tools to gather evidence about the senses of the target word before answering:",
        ("- sense_frequency: how often each sense is annotated in SemCor. "
         "Frequent senses are not always the right ones."),
        "- lesk_overlap: words the sentence shares with each sense's definition and examples.",
        "- lesk_emb_scores: semantic similarity between the document and each sense's definition.",
        "- semcor_examples(sense): real sentences where the word has that sense.",
        "- related_senses(sense): synonyms, more general and more specific concepts of that sense.",
        "Every tool is imperfect: use them to test your hypotheses, not as votes.",
        ("When you hesitate between senses, compare them with semcor_examples or related_senses "
         "before deciding."),
        "You can call at most 4 tools. When you are done, answer with the number of the sense only.",
    ]


@pytest.mark.parametrize("left_out", TOOL_NAMES)
def test_instructions_without_a_tool_do_not_mention_it(left_out):
    lines = agent_instructions([left_out])
    assert not any(left_out in line for line in lines)
    assert len(lines) == len(AGENT_INSTRUCTIONS) - 1


def test_the_compare_hint_names_only_the_tools_left():
    lines = agent_instructions(["semcor_examples"])
    assert "When you hesitate between senses, compare them with related_senses before deciding." in lines
    lines = agent_instructions(["semcor_examples", "related_senses"])
    assert not any(line.startswith("When you hesitate") for line in lines)


def test_unknown_tools_or_no_tool_left_are_rejected():
    with pytest.raises(ValueError, match="unknown tools"):
        agent_instructions(["wikipedia"])
    with pytest.raises(ValueError, match="at least one tool"):
        agent_instructions(TOOL_NAMES)


def test_ablated_loop_gives_the_model_only_the_other_tools(tools, by_id):
    note = by_id["d000.s006.t000"]
    chat = ScriptedChat(responses=[call("lesk_overlap", 1), AIMessage("1")])
    state = ReActAgent(tools, StubLLM("2"), StubLLM("3"), chat, ["semcor_examples"]).run(note)
    kept = [name for name in TOOL_NAMES if name != "semcor_examples"]
    assert chat.bound_tools == [kept, kept]  # first turn and next turns
    assert "semcor_examples" not in state["messages"][0].text
    assert (state["route"], state["final_answer"]) == ("agent", 1)


def test_v3_prompt_includes_surrounding_sentences_and_v3_instructions(tools, by_id):
    note = by_id["d000.s006.t000"]
    lines = build_v3_prompt(note, tools.senses(note), tools.surrounding_sentences(note)).splitlines()
    assert lines[1].startswith("Previous sentence: ")
    assert lines[2].startswith("Sentence: You did not [note] that the homeless people")
    assert lines[3].startswith("Next sentence: ")
    text = "\n".join(lines)
    assert "lesk_emb_similarity" in text
    assert "lesk_emb_scores" not in text
    assert "low frequency or no SemCor examples" in text
    assert v3_instructions(["lesk_emb_similarity"])


def test_v3_react_loop_uses_similarity_only_and_keeps_direct_fallback(tools, by_id):
    note = by_id["d000.s006.t000"]
    chat = ScriptedChat(responses=[call("lesk_emb_similarity", 1), AIMessage("1")])
    deep = StubLLM("3")
    state = ReActAgent(tools, StubLLM("2"), deep, chat, version=3).run(note)
    assert (state["route"], state["agent_status"], state["final_answer"]) == ("agent", "answered", 1)
    assert chat.bound_tools == [list(V3_TOOL_NAMES), list(V3_TOOL_NAMES)]
    assert "Previous sentence:" in state["messages"][0].text
    tool_msg = next(m for m in state["messages"] if isinstance(m, ToolMessage))
    assert "frequency" not in tool_msg.content.lower()
    assert deep.prompts == []

    cut = AIMessage("", response_metadata={"finish_reason": "MAX_TOKENS"})
    deep_cut = StubLLM("3")
    state_cut = ReActAgent(
        tools, StubLLM("2"), deep_cut, ScriptedChat(responses=[call("lesk_overlap", 1), cut]), version=3
    ).run(note)
    assert (state_cut["route"], state_cut["final_answer"]) == ("no-evidence", 3)
    assert deep_cut.prompts == [build_prompt(note, tools.senses(note))]
