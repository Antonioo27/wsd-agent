"""Run the direct-prompt LLM baseline on one dataset (docs/DECISIONS.md, D-015, D-016).

Gemma 4 26B on the free Gemini API, with thinking off (MINIMAL) or on (HIGH).
Answers are cached in cache/llm.jsonl: rerunning the same command sends no
new request, and an interrupted run resumes from the missing instances.

The run is saved in results/ (predictions, official score, config.json) with
outcomes.jsonl: one line per instance with the LLM's raw answer, attempts,
latency and reasoning tokens.

Usage:
    uv run --env-file .env python scripts/run_llm_direct.py --thinking MINIMAL
    uv run --env-file .env python scripts/run_llm_direct.py --thinking HIGH --workers 10
    uv run --env-file .env python scripts/run_llm_direct.py --limit 5   # smoke test, not saved
"""

import argparse
import json
import statistics
import threading
import time
from collections import Counter
from dataclasses import asdict
from importlib.metadata import version
from pathlib import Path

from wsd_agent.corpus import load_corpus
from wsd_agent.direct_prompt import DirectPrompt
from wsd_agent.llm import LLM, THINKING_LEVELS, LLMConfig
from wsd_agent.predictions import save_run
from wsd_agent.wordnet import candidates, load_wordnet

DATASETS = Path(__file__).resolve().parents[1] / "data/WSD_Evaluation_Framework/Evaluation_Datasets"


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dataset", default="semeval2007")
    parser.add_argument("--thinking", choices=THINKING_LEVELS, default="MINIMAL")
    parser.add_argument("--workers", type=int, default=5, help="concurrent requests")
    parser.add_argument("--max-output-tokens", type=int, default=4096,
                        help="caps the reasoning when thinking is HIGH")
    parser.add_argument("--limit", type=int, help="only the first N instances; the run is not saved")
    args = parser.parse_args()

    folder = DATASETS / args.dataset
    instances = list(load_corpus(folder / f"{args.dataset}.data.xml").instances())
    if args.limit:
        instances = instances[: args.limit]
    wordnet = load_wordnet()
    config = LLMConfig(thinking_level=args.thinking, max_output_tokens=args.max_output_tokens)
    system = DirectPrompt(LLM(config), wordnet)

    n_queries = sum(len(candidates(wordnet, i.lemma, i.pos)) > 1 for i in instances)
    print(f"{args.dataset}: {len(instances)} instances, {n_queries} polysemous sent to "
          f"{config.model} (thinking {config.thinking_level}, {args.workers} workers)", flush=True)
    done = [0]
    lock = threading.Lock()

    def progress(index, reply):
        with lock:
            done[0] += 1
            source = "cache" if reply.cached else f"attempts {reply.attempts}"
            print(f"[{time.strftime('%H:%M:%S')}] {done[0]}/{n_queries} -> {reply.text!r} ({source})",
                  flush=True)

    start = time.time()
    predictions, outcomes = system.predict(instances, workers=args.workers, on_reply=progress)
    minutes = (time.time() - start) / 60

    replies = [o.reply for o in outcomes if o.reply is not None]
    sent = [r for r in replies if not r.cached]
    thoughts = [r.thoughts_tokens for r in replies if r.thoughts_tokens]
    stats = {
        "status": dict(Counter(o.status for o in outcomes)),
        "finish_reason": dict(Counter(str(r.finish_reason) for r in replies if r.text is not None)),
        "replies_from_cache": len(replies) - len(sent),
        "requests_sent": sum(r.attempts for r in sent),
        "median_latency_s": round(statistics.median(r.latency for r in replies if r.latency), 2)
        if any(r.latency for r in replies) else None,
        "thoughts_tokens_total": sum(thoughts),
        "thoughts_tokens_median": statistics.median(thoughts) if thoughts else None,
        "minutes": round(minutes, 1),
    }
    print(json.dumps(stats, indent=2))
    if args.limit:
        print("--limit given: run not saved")
        return

    params = {
        "model": config.model,
        "temperature": config.temperature,
        "thinking_level": config.thinking_level,
        "max_output_tokens": config.max_output_tokens,
        "workers": args.workers,
        "prompt": "direct: sentence with [target], numbered senses (definition + examples), "
                  "answer with the number only",
        "sense_order": "WordNet",
        "monosemous": "answered without the LLM",
        "invalid_or_failed": "no answer",
        "google_genai": version("google-genai"),
        "stats": stats,
    }
    system_name = f"llm-direct-{config.thinking_level.lower()}"
    result = save_run(system_name, args.dataset, predictions,
                      folder / f"{args.dataset}.gold.key.txt", params)
    with (result.run_dir / "outcomes.jsonl").open("w", encoding="utf-8") as f:
        for outcome in outcomes:
            f.write(json.dumps(asdict(outcome), ensure_ascii=False) + "\n")
    s = result.score
    print(f"{system_name} {args.dataset}: P {s.precision} R {s.recall} F1 {s.f1} -> {result.run_dir}")


if __name__ == "__main__":
    main()
