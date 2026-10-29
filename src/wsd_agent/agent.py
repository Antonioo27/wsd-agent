"""Hybrid WSD agent built with LangGraph, version 1 (docs/DECISIONS.md, D-018, D-019).

One run of the graph disambiguates one instance:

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
The state keeps the route each instance took, for the analysis of a run.
"""

import threading
from collections.abc import Callable, Iterable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from typing import TypedDict

from langgraph.graph import END, START, StateGraph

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


def build_graph(tools: WSDTools, fast_llm: LLM, deep_llm: LLM):
    """The compiled LangGraph graph; fast_llm must have thinking off (D-018)."""
    # NLTK's WordNet reader loads its files lazily and is not thread-safe, so
    # only one run at a time computes candidates and evidence (milliseconds);
    # the LLM calls of different runs still overlap.
    tools_lock = threading.Lock()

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

    def after_prepare(state: WSDState) -> str:
        return "fast_answer" if len(state["senses"]) > 1 else END

    def router(state: WSDState) -> str:
        evidence = state["evidence"]
        agree = (
            state["fast_answer"] is not None
            and state["fast_answer"] == evidence.mfs_vote == evidence.lesk_emb_vote
        )
        return "accept" if agree else "deepen"

    graph = StateGraph(WSDState)
    for name, node in [("prepare", prepare), ("fast_answer", fast_answer), ("accept", accept),
                       ("deepen", deepen), ("validate", validate)]:
        graph.add_node(name, node)
    graph.add_edge(START, "prepare")
    graph.add_conditional_edges("prepare", after_prepare, ["fast_answer", END])
    graph.add_conditional_edges("fast_answer", router, ["accept", "deepen"])
    graph.add_edge("accept", END)
    graph.add_edge("deepen", "validate")
    graph.add_edge("validate", END)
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
