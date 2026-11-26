"""Run the hybrid LangGraph agent on one dataset (docs/DECISIONS.md, D-018, D-019, D-020).

The fast answer is the direct prompt with thinking off: the same request as
scripts/run_llm_direct.py --thinking MINIMAL, so its answers come from the
cache. Only the deepened instances (fast answer different from the MFS or
Lesk+emb vote) send new requests, with thinking off or on (--deep-thinking):
- version 1: one call with the evidence of the five tools;
- version 2: a ReAct loop where the LLM calls the tools it wants (at most 4);
  when it gives no valid answer, the direct prompt without evidence answers.
  --without-tool leaves a tool out of the loop (ablation, D-025); the system
  name gets a "-no-<tool>" suffix.

The run is saved in results/ with outcomes.jsonl (one line per instance:
route, fast/MFS/Lesk+emb/deepened/final answers, the LLM replies; in version 2
also the conversation and the tool calls) and graph.mmd (the graph as a
Mermaid diagram).

Usage:
    uv run --env-file .env python scripts/run_agent.py --deep-thinking MINIMAL
    uv run --env-file .env python scripts/run_agent.py --deep-thinking HIGH --workers 10
    uv run --env-file .env python scripts/run_agent.py --version 2 --deep-thinking HIGH
    uv run --env-file .env python scripts/run_agent.py --version 2 --deep-thinking HIGH \
        --dataset senseval2 --without-tool semcor_examples
    uv run --env-file .env python scripts/run_agent.py --limit 20   # smoke test, not saved
"""

import argparse
import json
import time
from collections import Counter
from dataclasses import asdict
from importlib.metadata import version
from pathlib import Path

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

from wsd_agent.agent import (
    LAST_TURN,
    MAX_TOOL_CALLS,
    TOOL_NAMES,
    V3_TOOL_NAMES,
    HybridAgent,
    ReActAgent,
    WSDState,
    agent_instructions,
    v3_instructions,
)
from wsd_agent.chat import DiskCache, chat_model
from wsd_agent.corpus import load_corpus
from wsd_agent.gold import load_gold
from wsd_agent.lesk import load_stopwords
from wsd_agent.lesk_emb import TermVectors
from wsd_agent.llm import LLM, THINKING_LEVELS, LLMConfig
from wsd_agent.predictions import save_run
from wsd_agent.tools import WSDTools
from wsd_agent.wordnet import load_wordnet

FRAMEWORK = Path(__file__).resolve().parents[1] / "data/WSD_Evaluation_Framework"
REPLIES = ("fast_reply", "deep_reply", "no_evidence_reply")


def conversation(state: WSDState) -> list[dict]:
    """The ReAct loop of version 2, without the prompt (build_agent_prompt rebuilds it)."""
    turns = []
    for message in state.get("messages", [])[1:]:
        if isinstance(message, AIMessage):
            usage = message.usage_metadata or {}
            turns.append({
                "role": "model",
                "text": message.text,
                "tool_calls": [{"name": c["name"], "args": c["args"]} for c in message.tool_calls],
                "finish_reason": message.response_metadata.get("finish_reason"),
                "input_tokens": usage.get("input_tokens"),
                "thoughts_tokens": usage.get("output_token_details", {}).get("reasoning", 0),
            })
        elif isinstance(message, HumanMessage):  # the request to answer, after the last tool call
            turns.append({"role": "user", "text": message.text})
        elif isinstance(message, ToolMessage):
            turns.append({"role": "tool", "name": message.name, "status": message.status,
                          "content": message.content})
    return turns


def outcome(state: WSDState) -> dict:
    """One line of outcomes.jsonl."""
    evidence = state.get("evidence")
    replies = {name: asdict(state[name]) for name in REPLIES if name in state}
    react = {}
    if state.get("messages"):  # empty unless the instance went through the loop
        turns = conversation(state)
        react = {
            "agent_status": state.get("agent_status"),
            "agent_error": state.get("agent_error"),
            "agent_answer": state.get("agent_answer"),
            "no_evidence_answer": state.get("no_evidence_answer"),
            "tool_calls": [c for t in turns if t["role"] == "model" for c in t["tool_calls"]],
            "conversation": turns,
        }
    return {
        "instance_id": state["instance"].id,
        "n_senses": len(state["senses"]),
        "route": state["route"],
        "fast_answer": state.get("fast_answer"),
        "mfs_vote": evidence.mfs_vote if evidence else None,
        "lesk_emb_vote": evidence.lesk_emb_vote if evidence else None,
        "deep_answer": state.get("deep_answer"),
        "final_answer": state["final_answer"],
        **react,
        **replies,
    }


def react_stats(outcomes: list[dict], gold_numbers: dict[str, set[int]]) -> dict:
    """Which tools the loop calls, and how often its answer follows the MFS (D-020).

    The answers that follow the MFS, or are sense 1, are compared with how often
    the MFS, or sense 1, is right (gold) on the same instances: much more of the
    first means the model trusts frequency too much.
    """
    looped = [o for o in outcomes if "conversation" in o]
    answered = [o for o in looped if o["agent_answer"] is not None]
    calls = [c for o in looped for c in o["tool_calls"]]
    with_mfs = [o for o in answered if o["mfs_vote"] is not None]
    gold = lambda o: gold_numbers.get(o["instance_id"], set())  # noqa: E731
    return {
        "instances": len(looped),
        "agent_status": dict(Counter(o["agent_status"] for o in looped)),
        "tool_calls_per_instance": dict(sorted(Counter(len(o["tool_calls"]) for o in looped).items())),
        "tool_calls": dict(Counter(c["name"] for c in calls).most_common()),
        "first_tool": dict(Counter(o["tool_calls"][0]["name"] for o in looped if o["tool_calls"])
                           .most_common()),
        "thoughts_tokens_total": sum(t.get("thoughts_tokens", 0) for o in looped
                                     for t in o["conversation"] if t["role"] == "model"),
        "answers": len(answered),
        "answer_is_mfs": sum(o["agent_answer"] == o["mfs_vote"] for o in with_mfs),
        "mfs_is_gold": sum(o["mfs_vote"] in gold(o) for o in with_mfs),
        "answer_is_sense_1": sum(o["agent_answer"] == 1 for o in answered),
        "sense_1_is_gold": sum(1 in gold(o) for o in answered),
        "answer_is_gold": sum(o["agent_answer"] in gold(o) for o in answered),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dataset", default="semeval2007")
    parser.add_argument("--version", type=int, choices=(1, 2, 3), default=1)
    parser.add_argument("--deep-thinking", choices=THINKING_LEVELS, default="MINIMAL")
    parser.add_argument("--workers", type=int, default=5, help="instances run concurrently")
    parser.add_argument("--max-output-tokens", type=int, default=4096)
    parser.add_argument("--limit", type=int, help="only the first N instances; the run is not saved")
    parser.add_argument("--outcomes", type=Path, help="also write outcomes.jsonl here (e.g. with --limit)")
    all_react_tools = tuple(dict.fromkeys((*TOOL_NAMES, *V3_TOOL_NAMES)))
    parser.add_argument("--without-tool", action="append", default=[], choices=all_react_tools,
                        metavar="TOOL", help="versions 2/3 only: leave TOOL out of the ReAct loop "
                        f"(repeatable; one of {', '.join(all_react_tools)})")
    args = parser.parse_args()
    if args.without_tool and args.version == 1:
        parser.error("--without-tool needs --version 2 or 3")
    allowed_tools = V3_TOOL_NAMES if args.version == 3 else TOOL_NAMES
    if invalid := [name for name in args.without_tool if name not in allowed_tools]:
        parser.error(f"invalid tool(s) for version {args.version}: {', '.join(invalid)}")
    # In tool order, so the system name does not depend on the order of the options.
    without_tools = [name for name in allowed_tools if name in args.without_tool]

    folder = FRAMEWORK / "Evaluation_Datasets" / args.dataset
    corpus = load_corpus(folder / f"{args.dataset}.data.xml")
    instances = list(corpus.instances())[: args.limit]
    semcor = FRAMEWORK / "Training_Corpora/SemCor"
    tools = WSDTools(load_wordnet(), corpus, load_corpus(semcor / "semcor.data.xml"),
                     load_gold(semcor / "semcor.gold.key.txt"), load_stopwords(), TermVectors.load())
    fast_llm = LLM(LLMConfig(thinking_level="MINIMAL", max_output_tokens=args.max_output_tokens))
    deep_config = LLMConfig(thinking_level=args.deep_thinking, max_output_tokens=args.max_output_tokens)
    deep_llm = fast_llm.with_config(deep_config)
    if args.version == 1:
        agent = HybridAgent(tools, fast_llm, deep_llm)
    else:
        chat_cache = DiskCache()
        cached_before = len(chat_cache)
        # The same limits for all the calls: requests and input tokens per minute.
        chat = chat_model(deep_config, chat_cache, fast_llm.limiter, fast_llm.token_limiter)
        agent = ReActAgent(tools, fast_llm, deep_llm, chat, without_tools, version=args.version)

    print(f"{args.dataset}: {len(instances)} instances, version {args.version}, deepening with "
          f"thinking {args.deep_thinking}, {args.workers} workers"
          + (f", without {', '.join(without_tools)}" if without_tools else ""), flush=True)
    done = [0]

    def progress(state):
        done[0] += 1
        deep = state.get("deep_reply")
        source = "" if deep is None else " (cache)" if deep.cached else f" (attempts {deep.attempts})"
        if state.get("messages"):
            called = [f"{c['name']}{c['args'].get('sense', '')}"
                      for m in state["messages"] if isinstance(m, AIMessage) for c in m.tool_calls]
            source = f" [{', '.join(called)}] {state.get('agent_status')}"
        print(f"[{time.strftime('%H:%M:%S')}] {done[0]}/{len(instances)} {state['instance'].id} "
              f"{state['route']}: fast {state.get('fast_answer')} -> final "
              f"{state['final_answer']}{source}", flush=True)

    start = time.time()
    predictions, states = agent.predict(instances, workers=args.workers, on_done=progress)
    outcomes = [outcome(s) for s in states]
    replies = [o[name] for o in outcomes for name in REPLIES if name in o]
    routes = dict(Counter(o["route"] for o in outcomes))
    requests_sent = sum(r["attempts"] for r in replies if not r["cached"])
    if args.version == 1:
        deepened = [o for o in outcomes if "deep_reply" in o]
        stats = {
            "routes": routes,
            "deepened_changed_answer": sum(o["deep_answer"] not in (None, o["fast_answer"])
                                           for o in deepened),
            "requests_sent": requests_sent,
            "deep_thoughts_tokens_total": sum(o["deep_reply"]["thoughts_tokens"] or 0
                                              for o in deepened),
        }
    else:
        gold_keys = load_gold(folder / f"{args.dataset}.gold.key.txt")
        gold_numbers = {s["instance"].id: {c.sense_number for c in s["senses"]
                                           if c.key in gold_keys.get(s["instance"].id, ())}
                        for s in states}
        stats = {
            "routes": routes,
            "requests_sent": requests_sent,  # direct prompts (fast answer, no evidence)
            # The ReAct loop: answers LangChain stored; its retries are not counted.
            "chat_requests_answered": len(chat_cache) - cached_before,
            "react": react_stats(outcomes, gold_numbers),
        }
    stats["minutes"] = round((time.time() - start) / 60, 1)
    print(json.dumps(stats, indent=2))
    if args.outcomes:
        write_outcomes(args.outcomes, outcomes)
    if args.limit:
        print("--limit given: run not saved")
        return

    if args.version == 1:
        system = f"agent-v1-deep-{args.deep_thinking.lower()}"
        params = {
            "architecture": "hybrid v1: fast answer -> router (fast = MFS = Lesk+emb) -> accept | deepen",
            "model": fast_llm.config.model,
            "fast_thinking_level": "MINIMAL",
            "deep_thinking_level": args.deep_thinking,
            "max_output_tokens": args.max_output_tokens,
            "workers": args.workers,
            "deepen_prompt": "direct prompt + (a) SemCor frequency (b) Lesk overlap (c) Lesk+emb "
                             "(d) one SemCor example, synonyms, hypernyms for every sense; "
                             "fast answer not shown",
            "invalid_deepened_answer": "fast answer kept",
            "langgraph": version("langgraph"),
            "google_genai": version("google-genai"),
            "stats": stats,
        }
    else:
        system = f"agent-v{args.version}-react-{args.deep_thinking.lower()}" + "".join(
            f"-no-{name}" for name in without_tools)
        instructions = v3_instructions(without_tools) if args.version == 3 else agent_instructions(without_tools)
        arch = (
            "hybrid v3: fast answer -> router (fast = MFS = Lesk+emb) -> accept | "
            "ReAct loop (surrounding sentences + similarity-only embeddings) -> validate -> no_evidence"
            if args.version == 3
            else "hybrid v2: fast answer -> router (fast = MFS = Lesk+emb) -> accept | "
                 "ReAct loop (agent <-> ToolNode) -> validate -> no_evidence"
        )
        prefix = (
            "direct prompt with previous/next sentences, without its last line + "
            if args.version == 3
            else "direct prompt without its last line + "
        )
        params = {
            "architecture": arch,
            "model": fast_llm.config.model,
            "fast_thinking_level": "MINIMAL",
            "deep_thinking_level": args.deep_thinking,
            "max_output_tokens": args.max_output_tokens,
            "workers": args.workers,
            "agent_prompt": prefix + " ".join(instructions),
            "without_tools": without_tools,
            "tool_choice": f"any at the first turn, then auto; after {MAX_TOOL_CALLS} tool calls "
                           f"a last turn without tools: {LAST_TURN!r}",
            "invalid_agent_answer": "direct prompt with the same thinking, without evidence; "
                                    "then the fast answer",
            "langgraph": version("langgraph"),
            "langchain_google_genai": version("langchain-google-genai"),
            "google_genai": version("google-genai"),
            "stats": stats,
        }
    result = save_run(system, args.dataset, predictions,
                      folder / f"{args.dataset}.gold.key.txt", params)
    write_outcomes(result.run_dir / "outcomes.jsonl", outcomes)
    (result.run_dir / "graph.mmd").write_text(agent.graph.get_graph().draw_mermaid(), encoding="utf-8")
    s = result.score
    print(f"{system} {args.dataset}: P {s.precision} R {s.recall} F1 {s.f1} -> {result.run_dir}")


def write_outcomes(path: Path, outcomes: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for o in outcomes:
            f.write(json.dumps(o, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
