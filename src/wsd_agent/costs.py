"""Requests and tokens spent by the LLM systems (docs/DECISIONS.md, D-023).

Every LLM call of a run is recorded in its outcomes.jsonl, with the token
counts reported by the API. Three formats, one per kind of system:

- direct prompt (scripts/run_llm_direct.py): "reply";
- agent v1 (scripts/run_agent.py --version 1): "fast_reply", "deep_reply";
- agent v2 (--version 2): "fast_reply", the model turns of "conversation"
  (the ReAct loop) and "no_evidence_reply".

A missing or null reply means the call was not made (e.g. a monosemous
instance). Only successful calls are recorded, so failed attempts (network
errors, server errors) are not counted: they depend on the connection, not on
the system. The visible output (a sense number or a tool call, a few tokens)
is not recorded and not counted; reasoning tokens are.
"""

import json
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Call:
    input_tokens: int
    thoughts_tokens: int  # 0 when reasoning is off
    cut: bool  # stopped at max_output_tokens (finish_reason MAX_TOKENS)


@dataclass(frozen=True)
class Cost:
    instances: int
    requests: int
    input_tokens: int
    thoughts_tokens: int
    cut: int  # calls stopped at max_output_tokens


def _call(record: Mapping, input_field: str) -> Call:
    input_tokens = record[input_field]
    if input_tokens is None:
        raise ValueError(f"call without input token count: {record!r}")
    return Call(
        input_tokens=input_tokens,
        thoughts_tokens=record.get("thoughts_tokens") or 0,
        cut=record["finish_reason"] == "MAX_TOKENS",
    )


def calls(outcome: Mapping) -> list[Call]:
    """The LLM calls made for one instance, in order, from its outcome record.

    A record only holds the fields of the steps the instance went through (an
    accepted instance has only "fast_reply", in v1 as in v2), so the calls are
    collected from every known field that is present.
    """
    if "status" not in outcome and "route" not in outcome:
        raise ValueError(f"{outcome.get('instance_id')}: unknown outcome format")
    turns = [t for t in outcome.get("conversation") or [] if t["role"] == "model"]
    return (
        [_call(outcome[f], "prompt_tokens") for f in ("reply", "fast_reply") if outcome.get(f)]
        + [_call(t, "input_tokens") for t in turns]
        + [_call(outcome[f], "prompt_tokens") for f in ("deep_reply", "no_evidence_reply")
           if outcome.get(f)]
    )


def load_calls(outcomes_path: str | Path) -> dict[str, list[Call]]:
    """{instance_id: calls} for every instance of a run."""
    with open(outcomes_path, encoding="utf-8") as f:
        outcomes = [json.loads(line) for line in f]
    return {o["instance_id"]: calls(o) for o in outcomes}


def total_cost(
    calls_by_id: Mapping[str, list[Call]], ids: Iterable[str] | None = None
) -> Cost:
    """Sum of the calls of ids (all instances if None)."""
    selected = [calls_by_id[i] for i in (calls_by_id if ids is None else ids)]
    flat = [call for instance_calls in selected for call in instance_calls]
    return Cost(
        instances=len(selected),
        requests=len(flat),
        input_tokens=sum(c.input_tokens for c in flat),
        thoughts_tokens=sum(c.thoughts_tokens for c in flat),
        cut=sum(c.cut for c in flat),
    )
