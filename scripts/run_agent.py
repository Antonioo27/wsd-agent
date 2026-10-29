"""Run the hybrid LangGraph agent, version 1, on one dataset (docs/DECISIONS.md, D-018, D-019).

The fast answer is the direct prompt with thinking off: the same request as
scripts/run_llm_direct.py --thinking MINIMAL, so its answers come from the
cache. Only the deepened instances (fast answer different from the MFS or
Lesk+emb vote) send new requests, with thinking off or on (--deep-thinking).

The run is saved in results/ with outcomes.jsonl (one line per instance:
route, fast/MFS/Lesk+emb/deepened/final answers, the LLM replies) and
graph.mmd (the graph as a Mermaid diagram).

Usage:
    uv run --env-file .env python scripts/run_agent.py --deep-thinking MINIMAL
    uv run --env-file .env python scripts/run_agent.py --deep-thinking HIGH --workers 10
    uv run --env-file .env python scripts/run_agent.py --limit 20   # smoke test, not saved
"""

import argparse
import json
import time
from collections import Counter
from dataclasses import asdict
from importlib.metadata import version
from pathlib import Path

from wsd_agent.agent import HybridAgent, WSDState
from wsd_agent.corpus import load_corpus
from wsd_agent.gold import load_gold
from wsd_agent.lesk import load_stopwords
from wsd_agent.lesk_emb import TermVectors
from wsd_agent.llm import LLM, THINKING_LEVELS, LLMConfig
from wsd_agent.predictions import save_run
from wsd_agent.tools import WSDTools
from wsd_agent.wordnet import load_wordnet

FRAMEWORK = Path(__file__).resolve().parents[1] / "data/WSD_Evaluation_Framework"


def outcome(state: WSDState) -> dict:
    """One line of outcomes.jsonl."""
    evidence = state.get("evidence")
    replies = {name: asdict(state[name]) for name in ("fast_reply", "deep_reply") if name in state}
    return {
        "instance_id": state["instance"].id,
        "n_senses": len(state["senses"]),
        "route": state["route"],
        "fast_answer": state.get("fast_answer"),
        "mfs_vote": evidence.mfs_vote if evidence else None,
        "lesk_emb_vote": evidence.lesk_emb_vote if evidence else None,
        "deep_answer": state.get("deep_answer"),
        "final_answer": state["final_answer"],
        **replies,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dataset", default="semeval2007")
    parser.add_argument("--deep-thinking", choices=THINKING_LEVELS, default="MINIMAL")
    parser.add_argument("--workers", type=int, default=5, help="instances run concurrently")
    parser.add_argument("--max-output-tokens", type=int, default=4096)
    parser.add_argument("--limit", type=int, help="only the first N instances; the run is not saved")
    args = parser.parse_args()

    folder = FRAMEWORK / "Evaluation_Datasets" / args.dataset
    corpus = load_corpus(folder / f"{args.dataset}.data.xml")
    instances = list(corpus.instances())[: args.limit]
    semcor = FRAMEWORK / "Training_Corpora/SemCor"
    tools = WSDTools(load_wordnet(), corpus, load_corpus(semcor / "semcor.data.xml"),
                     load_gold(semcor / "semcor.gold.key.txt"), load_stopwords(), TermVectors.load())
    fast_llm = LLM(LLMConfig(thinking_level="MINIMAL", max_output_tokens=args.max_output_tokens))
    deep_llm = fast_llm.with_config(
        LLMConfig(thinking_level=args.deep_thinking, max_output_tokens=args.max_output_tokens))
    agent = HybridAgent(tools, fast_llm, deep_llm)

    print(f"{args.dataset}: {len(instances)} instances, deepening with thinking "
          f"{args.deep_thinking}, {args.workers} workers", flush=True)
    done = [0]

    def progress(state):
        done[0] += 1
        deep = state.get("deep_reply")
        source = "" if deep is None else " (cache)" if deep.cached else f" (attempts {deep.attempts})"
        print(f"[{time.strftime('%H:%M:%S')}] {done[0]}/{len(instances)} {state['instance'].id} "
              f"{state['route']}: fast {state.get('fast_answer')} -> final "
              f"{state['final_answer']}{source}", flush=True)

    start = time.time()
    predictions, states = agent.predict(instances, workers=args.workers, on_done=progress)
    outcomes = [outcome(s) for s in states]
    deepened = [o for o in outcomes if "deep_reply" in o]
    sent = [o["deep_reply"] for o in deepened if not o["deep_reply"]["cached"]]
    sent += [o["fast_reply"] for o in outcomes if "fast_reply" in o and not o["fast_reply"]["cached"]]
    stats = {
        "routes": dict(Counter(o["route"] for o in outcomes)),
        "deepened_changed_answer": sum(o["deep_answer"] not in (None, o["fast_answer"])
                                       for o in deepened),
        "requests_sent": sum(r["attempts"] for r in sent),
        "deep_thoughts_tokens_total": sum(o["deep_reply"]["thoughts_tokens"] or 0 for o in deepened),
        "minutes": round((time.time() - start) / 60, 1),
    }
    print(json.dumps(stats, indent=2))
    if args.limit:
        print("--limit given: run not saved")
        return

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
    system = f"agent-v1-deep-{args.deep_thinking.lower()}"
    result = save_run(system, args.dataset, predictions,
                      folder / f"{args.dataset}.gold.key.txt", params)
    with (result.run_dir / "outcomes.jsonl").open("w", encoding="utf-8") as f:
        for o in outcomes:
            f.write(json.dumps(o, ensure_ascii=False) + "\n")
    (result.run_dir / "graph.mmd").write_text(agent.graph.get_graph().draw_mermaid(), encoding="utf-8")
    s = result.score
    print(f"{system} {args.dataset}: P {s.precision} R {s.recall} F1 {s.f1} -> {result.run_dir}")


if __name__ == "__main__":
    main()
