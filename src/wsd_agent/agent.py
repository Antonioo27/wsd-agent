"""Hybrid WSD agent built with LangGraph (docs/DECISIONS.md, D-018, D-019, D-020).

One run of the graph disambiguates one instance. Version 1 (build_graph):

    START -> prepare --(one candidate or none)--> END
                |
                v
           fast_answer  (direct prompt, thinking off: the same request as the
                |        direct-prompt baseline, so it comes from its cache)
                v
             router  --(fast answer = MFS vote = Lesk+emb vote)--> accept -> END
                |
                v (otherwise)
              deepen  (direct prompt + the evidence of the five tools)
                |
                v
             validate  (a valid deepened answer, else the fast answer) -> END

The tools run locally in `prepare`; only fast_answer and deepen call the LLM.

Version 2 (build_react_graph) keeps prepare, fast_answer, the router and
accept, and replaces deepen with a ReAct loop where the LLM picks the tools:

    router --(disagreement)--> agent <--> tools  (ToolNode: runs the calls of a
                                 |                turn; once 4 calls are made, the
                                 |                last turn has no tools and a
                                 |                message asking for the answer)
                                 v (no tool call)
                              validate --(a sense number)--> END
                                 |
                                 v (cut by max tokens, invalid answer, API error)
                            no_evidence  (direct prompt, thinking on; if that
                                 |        fails too, the fast answer) -> END

The state keeps the route each instance took, and in version 2 the whole
conversation (messages), for the analysis of a run.
"""

import threading
from collections.abc import Callable, Iterable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from typing import Annotated, TypedDict

from langchain_core.exceptions import (
    ModelAuthenticationError,
    ModelInvalidRequestError,
    ModelNotFoundError,
    ModelPermissionDeniedError,
)
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AnyMessage, HumanMessage, ToolMessage
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition

from wsd_agent.corpus import Instance
from wsd_agent.direct_prompt import build_prompt, parse_answer
from wsd_agent.llm import LLM, LLMReply
from wsd_agent.tools import (
    RelatedSenses,
    SenseEmbScore,
    SenseFrequency,
    SenseOverlap,
    WSDTools,
    format_emb_scores,
    format_frequency,
    format_overlap,
    langchain_tools,
)
from wsd_agent.wordnet import Candidate


@dataclass(frozen=True)
class Evidence:
    """Output of the five tools for every candidate sense, in WordNet order."""

    frequency: list[SenseFrequency]
    overlap: list[SenseOverlap]
    emb_scores: list[SenseEmbScore]
    examples: list[list[str]]  # one SemCor sentence per sense, if any
    related: list[RelatedSenses]

    @property
    def mfs_vote(self) -> int | None:
        """Most frequent sense in SemCor; ties to the earlier sense; None if never seen."""
        best = max(self.frequency, key=lambda r: r.count)  # max() keeps the first maximum
        return best.sense_number if best.count > 0 else None

    @property
    def lesk_emb_vote(self) -> int:
        return max(self.emb_scores, key=lambda r: r.score).sense_number


def gather_evidence(tools: WSDTools, instance: Instance, senses: list[Candidate]) -> Evidence:
    numbers = [c.sense_number for c in senses]
    return Evidence(
        frequency=tools.sense_frequency(instance),
        overlap=tools.lesk_overlap(instance),
        emb_scores=tools.lesk_emb_scores(instance),
        examples=[tools.semcor_examples(instance, n, limit=1) for n in numbers],
        related=[tools.related_senses(instance, n) for n in numbers],
    )


def build_deepen_prompt(instance: Instance, senses: list[Candidate], evidence: Evidence) -> str:
    """The direct prompt, without its last line, followed by the evidence of the tools."""
    direct = build_prompt(instance, senses).splitlines()[:-1]
    per_sense = []
    for n, examples, related in zip(
        (c.sense_number for c in senses), evidence.examples, evidence.related
    ):
        hypernyms = "; ".join(words for words, _ in related.hypernyms)
        per_sense.append(
            f"{n}. example: " + (f'"{examples[0]}"' if examples else "-")
            + f" | synonyms: {', '.join(related.synonyms) or '-'}"
            + f" | more general: {hypernyms or '-'}"
        )
    return "\n".join([
        *direct,
        "",
        "Evidence from other sources. Each one is imperfect: weigh it, do not just follow the majority.",
        "",
        "(a) " + format_frequency(evidence.frequency),
        "Frequent senses are not always the right ones.",
        "",
        "(b) " + format_overlap(evidence.overlap),
        "",
        "(c) " + format_emb_scores(evidence.emb_scores),
        "",
        "(d) Usage in SemCor and related words of each sense:",
        *per_sense,
        "",
        "Decide from the meaning of the target word in this sentence. "
        "Answer with the number of the sense only.",
    ])


class WSDState(TypedDict, total=False):
    instance: Instance
    senses: list[Candidate]
    evidence: Evidence
    fast_answer: int | None
    fast_reply: LLMReply
    deep_answer: int | None
    deep_reply: LLMReply
    final_answer: int | None
    # "monosemous", "no-candidates", "accepted", "deepened",
    # "fallback" (deepened answer invalid: fast answer kept), "no-answer"
    route: str


def _first_steps(
    state_schema: type, tools: WSDTools, fast_llm: LLM, tools_lock: threading.Lock, deepen: str
) -> StateGraph:
    """The steps v1 and v2 share: prepare, fast_answer, the router and accept.

    The router sends disagreements to the node named deepen, which the caller adds.
    """

    def prepare(state: WSDState) -> WSDState:
        instance = state["instance"]
        with tools_lock:
            senses = tools.senses(instance)
            if not senses:
                return {"senses": senses, "final_answer": None, "route": "no-candidates"}
            if len(senses) == 1:
                return {"senses": senses, "final_answer": 1, "route": "monosemous"}
            return {"senses": senses, "evidence": gather_evidence(tools, instance, senses)}

    def fast_answer(state: WSDState) -> WSDState:
        reply = fast_llm.generate(build_prompt(state["instance"], state["senses"]))
        return {"fast_reply": reply, "fast_answer": parse_answer(reply.text, len(state["senses"]))}

    def accept(state: WSDState) -> WSDState:
        return {"final_answer": state["fast_answer"], "route": "accepted"}

    def after_prepare(state: WSDState) -> str:
        return "fast_answer" if len(state["senses"]) > 1 else END

    def router(state: WSDState) -> str:
        evidence = state["evidence"]
        agree = (
            state["fast_answer"] is not None
            and state["fast_answer"] == evidence.mfs_vote == evidence.lesk_emb_vote
        )
        return "accept" if agree else deepen

    graph = StateGraph(state_schema)
    for name, node in [("prepare", prepare), ("fast_answer", fast_answer), ("accept", accept)]:
        graph.add_node(name, node)
    graph.add_edge(START, "prepare")
    graph.add_conditional_edges("prepare", after_prepare, ["fast_answer", END])
    graph.add_conditional_edges("fast_answer", router, ["accept", deepen])
    graph.add_edge("accept", END)
    return graph


def build_graph(tools: WSDTools, fast_llm: LLM, deep_llm: LLM):
    """The compiled LangGraph graph; fast_llm must have thinking off (D-018)."""
    # NLTK's WordNet reader loads its files lazily and is not thread-safe, so
    # only one run at a time computes candidates and evidence (milliseconds);
    # the LLM calls of different runs still overlap.
    tools_lock = threading.Lock()

    def deepen(state: WSDState) -> WSDState:
        prompt = build_deepen_prompt(state["instance"], state["senses"], state["evidence"])
        reply = deep_llm.generate(prompt)
        return {"deep_reply": reply, "deep_answer": parse_answer(reply.text, len(state["senses"]))}

    def validate(state: WSDState) -> WSDState:
        if state["deep_answer"] is not None:
            return {"final_answer": state["deep_answer"], "route": "deepened"}
        if state["fast_answer"] is not None:
            return {"final_answer": state["fast_answer"], "route": "fallback"}
        return {"final_answer": None, "route": "no-answer"}

    graph = _first_steps(WSDState, tools, fast_llm, tools_lock, deepen="deepen")
    graph.add_node("deepen", deepen)
    graph.add_node("validate", validate)
    graph.add_edge("deepen", "validate")
    graph.add_edge("validate", END)
    return graph.compile()


MAX_TOOL_CALLS = 4  # per instance (D-020); then the model must answer

# The tools of the ReAct loop, in the order of the prompt and of langchain_tools().
TOOL_NAMES = ("sense_frequency", "lesk_overlap", "lesk_emb_scores", "semcor_examples",
              "related_senses")
_TOOL_LINES = {
    "sense_frequency": ("- sense_frequency: how often each sense is annotated in SemCor. "
                        "Frequent senses are not always the right ones."),
    "lesk_overlap": "- lesk_overlap: words the sentence shares with each sense's definition and examples.",
    "lesk_emb_scores": ("- lesk_emb_scores: semantic similarity between the document and each "
                        "sense's definition."),
    "semcor_examples": "- semcor_examples(sense): real sentences where the word has that sense.",
    "related_senses": ("- related_senses(sense): synonyms, more general and more specific "
                       "concepts of that sense."),
}
# Tools the prompt suggests to compare two senses with.
_COMPARE_TOOLS = ("semcor_examples", "related_senses")


def _build_tool_instructions(
    tool_names: tuple[str, ...],
    tool_lines: dict[str, str],
    caution: str,
    without_tools: Iterable[str] = (),
) -> list[str]:
    without = set(without_tools)
    if unknown := without - set(tool_names):
        raise ValueError(f"unknown tools: {sorted(unknown)}")
    kept = [name for name in tool_names if name not in without]
    if not kept:
        raise ValueError("at least one tool must be left")
    lines = [
        "You can call tools to gather evidence about the senses of the target word before answering:",
        *(tool_lines[name] for name in kept),
        caution,
    ]
    if compare := [name for name in _COMPARE_TOOLS if name in kept]:
        lines.append(f"When you hesitate between senses, compare them with {' or '.join(compare)} "
                     "before deciding.")
    lines.append(f"You can call at most {MAX_TOOL_CALLS} tools. "
                 "When you are done, answer with the number of the sense only.")
    return lines


def agent_instructions(without_tools: Iterable[str] = ()) -> list[str]:
    """The tool instructions of the ReAct prompt, without the tools named in without_tools.

    With no tool left out they are the prompt of every v2 run (D-020); leaving
    tools out is the ablation of D-025.
    """
    return _build_tool_instructions(
        TOOL_NAMES,
        _TOOL_LINES,
        "Every tool is imperfect: use them to test your hypotheses, not as votes.",
        without_tools,
    )


V3_TOOL_NAMES = ("sense_frequency", "lesk_overlap", "lesk_emb_similarity", "semcor_examples",
                 "related_senses")
_V3_TOOL_LINES = {
    "sense_frequency": _TOOL_LINES["sense_frequency"],
    "lesk_overlap": _TOOL_LINES["lesk_overlap"],
    "lesk_emb_similarity": ("- lesk_emb_similarity: semantic similarity between each sense's "
                            "extended definition and the document (without frequency)."),
    "semcor_examples": ("- semcor_examples(sense): real sentences where the word has that sense "
                        "(no examples only means the sense is rare in SemCor, not wrong)."),
    "related_senses": _TOOL_LINES["related_senses"],
}


def v3_instructions(without_tools: Iterable[str] = ()) -> list[str]:
    """Tool instructions for version 3: pure similarity and anti-frequency-bias guidance."""
    return _build_tool_instructions(
        V3_TOOL_NAMES,
        _V3_TOOL_LINES,
        "Every tool is imperfect: use them to test your hypotheses, not as votes. "
        "Do not reject a sense just because it has low frequency or no SemCor examples.",
        without_tools,
    )


AGENT_INSTRUCTIONS = agent_instructions()
LAST_TURN = "You have used all your tool calls. Answer now with the number of the sense only."

# Errors of a wrong request: a bug to fix, not bad luck to fall back from.
_WRONG_REQUEST = (ModelInvalidRequestError, ModelAuthenticationError,
                  ModelPermissionDeniedError, ModelNotFoundError)


def build_agent_prompt(
    instance: Instance, senses: list[Candidate], without_tools: Iterable[str] = ()
) -> str:
    """The direct prompt, without its last line, followed by the tool instructions."""
    return "\n".join([*build_prompt(instance, senses).splitlines()[:-1], "",
                      *agent_instructions(without_tools)])


def build_v3_prompt(
    instance: Instance,
    senses: list[Candidate],
    neighbors: tuple[str | None, str | None] = (None, None),
    without_tools: Iterable[str] = (),
) -> str:
    """Direct prompt with previous/next document sentences and v3 tool instructions."""
    direct = build_prompt(instance, senses).splitlines()[:-1]
    prev_text, next_text = neighbors
    context_lines = []
    if prev_text:
        context_lines.append(f"Previous sentence: {prev_text}")
    context_lines.append(direct[1])
    if next_text:
        context_lines.append(f"Next sentence: {next_text}")
    return "\n".join([direct[0], *context_lines, *direct[2:], "", *v3_instructions(without_tools)])


def tool_calls_made(messages: list[AnyMessage]) -> int:
    return sum(isinstance(m, ToolMessage) for m in messages)


class ReActState(WSDState, total=False):
    messages: Annotated[list[AnyMessage], add_messages]  # each node appends to the conversation
    agent_status: str  # "answered", "cut" (MAX_TOKENS), "invalid" (not a sense number), "error"
    agent_error: str
    agent_answer: int | None
    no_evidence_reply: LLMReply
    no_evidence_answer: int | None


def build_react_graph(
    tools: WSDTools, fast_llm: LLM, deep_llm: LLM, chat: BaseChatModel,
    without_tools: Iterable[str] = (), version: int = 2,
):
    """Versions 2 and 3: the deepening is a ReAct loop of chat and the tools (D-020).

    chat is the LangChain model of the loop (thinking on); deep_llm, with the
    same settings, answers the direct prompt without evidence when the loop
    gives no valid answer; if that fails too, the fast answer is kept.

    without_tools leaves tools out of the loop, both from the prompt and from
    the tools given to the model (ablation, D-025). The router does not use
    the loop's tools, so the same instances reach the loop.
    Version 3 adds surrounding document sentences to the loop prompt and uses
    similarity-only embeddings (lesk_emb_similarity).
    """
    if version not in (2, 3):
        raise ValueError(f"unsupported ReAct version: {version}")
    without_tools = tuple(without_tools)
    if version == 3:
        v3_instructions(without_tools)
    else:
        agent_instructions(without_tools)  # rejects unknown names, or leaving no tool
    tools_lock = threading.Lock()  # see build_graph
    lc_tools = [
        t for t in langchain_tools(tools, tools_lock, similarity_only=(version == 3))
        if t.name not in without_tools
    ]
    first_turn = chat.bind_tools(lc_tools, tool_choice="any")  # at least one tool (D-020)
    next_turns = chat.bind_tools(lc_tools)  # the model decides: a tool or the answer

    def agent(state: ReActState) -> ReActState:
        conversation = state.get("messages", [])
        if not conversation:
            prompt = (
                build_v3_prompt(
                    state["instance"],
                    state["senses"],
                    tools.surrounding_sentences(state["instance"]),
                    without_tools,
                )
                if version == 3
                else build_agent_prompt(state["instance"], state["senses"], without_tools)
            )
            new = [HumanMessage(prompt)]
            model = first_turn
        elif tool_calls_made(conversation) >= MAX_TOOL_CALLS:
            # No tools at all: Gemma ignores tool_choice="none" (D-020).
            new = [HumanMessage(LAST_TURN)]
            model = chat
        else:
            new = []
            model = next_turns
        try:
            reply = model.invoke([*conversation, *new])
        except _WRONG_REQUEST:
            raise
        except Exception as e:  # noqa: BLE001 - server errors after the retries, timeouts
            return {"messages": new, "agent_status": "error",
                    "agent_error": f"{type(e).__name__}: {e}"}
        return {"messages": [*new, reply]}

    def after_agent(state: ReActState) -> str:
        if tool_calls_made(state["messages"]) >= MAX_TOOL_CALLS:
            return "validate"  # the last turn: no more tools, whatever the reply
        # tools_condition: "tools" if the last reply calls tools, else END.
        return "validate" if tools_condition(state) == END else "tools"

    def validate(state: ReActState) -> ReActState:
        last = state["messages"][-1]
        if state.get("agent_status") == "error":
            status, answer = "error", None
        elif last.response_metadata.get("finish_reason") == "MAX_TOKENS":
            status, answer = "cut", None
        else:
            answer = parse_answer(last.text, len(state["senses"]))
            status = "answered" if answer is not None else "invalid"
        if answer is None:
            return {"agent_status": status, "agent_answer": None}
        return {"agent_status": status, "agent_answer": answer,
                "final_answer": answer, "route": "agent"}

    def no_evidence(state: ReActState) -> ReActState:
        reply = deep_llm.generate(build_prompt(state["instance"], state["senses"]))
        answer = parse_answer(reply.text, len(state["senses"]))
        update = {"no_evidence_reply": reply, "no_evidence_answer": answer}
        if answer is not None:
            return {**update, "final_answer": answer, "route": "no-evidence"}
        if state["fast_answer"] is not None:
            return {**update, "final_answer": state["fast_answer"], "route": "fallback"}
        return {**update, "final_answer": None, "route": "no-answer"}

    def after_validate(state: ReActState) -> str:
        return END if state["agent_answer"] is not None else "no_evidence"

    graph = _first_steps(ReActState, tools, fast_llm, tools_lock, deepen="agent")
    graph.add_node("agent", agent)
    graph.add_node("tools", ToolNode(lc_tools))
    graph.add_node("validate", validate)
    graph.add_node("no_evidence", no_evidence)
    graph.add_conditional_edges("agent", after_agent, ["tools", "validate"])
    graph.add_edge("tools", "agent")
    graph.add_conditional_edges("validate", after_validate, [END, "no_evidence"])
    graph.add_edge("no_evidence", END)
    return graph.compile()


class HybridAgent:
    def __init__(self, tools: WSDTools, fast_llm: LLM, deep_llm: LLM):
        self.graph = build_graph(tools, fast_llm, deep_llm)

    def run(self, instance: Instance) -> WSDState:
        return self.graph.invoke({"instance": instance})

    def predict(
        self,
        instances: Iterable[Instance],
        workers: int = 1,
        on_done: Callable[[WSDState], None] | None = None,
    ) -> tuple[dict[str, str], list[WSDState]]:
        """Run the graph on every instance, up to workers at a time.

        Returns {instance_id: sense_key} and the final state of each run, in
        the order of instances; on_done(state) is called as each run ends.
        """
        lock = threading.Lock()

        def work(instance: Instance) -> WSDState:
            state = self.run(instance)
            if on_done:
                with lock:
                    on_done(state)
            return state

        with ThreadPoolExecutor(max_workers=workers) as pool:
            states = list(pool.map(work, instances))
        predictions = {
            s["instance"].id: s["senses"][s["final_answer"] - 1].key
            for s in states
            if s["final_answer"] is not None
        }
        return predictions, states


class ReActAgent(HybridAgent):
    """Versions 2 and 3 of the agent: the same runs and predictions, with build_react_graph."""

    def __init__(self, tools: WSDTools, fast_llm: LLM, deep_llm: LLM, chat: BaseChatModel,
                 without_tools: Iterable[str] = (), version: int = 2):
        self.graph = build_react_graph(tools, fast_llm, deep_llm, chat, without_tools,
                                       version=version)
