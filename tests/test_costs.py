"""Tests for the requests and tokens of the LLM systems."""

import json

import pytest

from wsd_agent.costs import Call, Cost, calls, load_calls, total_cost


def _reply(prompt_tokens, thoughts_tokens=None, finish_reason="STOP"):
    return {"text": "1", "finish_reason": finish_reason, "prompt_tokens": prompt_tokens,
            "thoughts_tokens": thoughts_tokens, "latency": 1.0, "attempts": 0, "cached": True}


def _turn(input_tokens, thoughts_tokens, finish_reason="STOP"):
    return {"role": "model", "text": "", "finish_reason": finish_reason,
            "input_tokens": input_tokens, "thoughts_tokens": thoughts_tokens}


def test_direct_prompt_has_one_call_and_none_when_monosemous():
    assert calls({"status": "llm", "reply": _reply(200)}) == [Call(200, 0, False)]
    assert calls({"status": "monosemous", "reply": None}) == []


def test_agent_v1_counts_the_fast_answer_and_the_deepen_call():
    outcome = {"route": "fallback", "fast_reply": _reply(200),
               "deep_reply": _reply(700, 4090, "MAX_TOKENS")}
    assert calls(outcome) == [Call(200, 0, False), Call(700, 4090, True)]


def test_agents_count_only_the_fast_answer_when_accepted_and_nothing_when_monosemous():
    assert calls({"route": "accepted", "fast_reply": _reply(200)}) == [Call(200, 0, False)]
    assert calls({"route": "monosemous", "fast_answer": None}) == []


def test_agent_v2_counts_every_model_turn_of_the_loop():
    # 4 tool calls, then the last turn without tools: 5 model turns, plus the fast answer.
    conversation = []
    for k in range(4):
        conversation += [_turn(600 + k, 100), {"role": "tool", "content": "..."}]
    conversation += [{"role": "user", "text": "Answer now"}, _turn(1500, 300)]
    outcome = {"route": "agent", "fast_reply": _reply(200), "conversation": conversation}
    result = calls(outcome)
    assert len(result) == 6
    assert result[0] == Call(200, 0, False)
    assert result[-1] == Call(1500, 300, False)


def test_agent_v2_counts_the_call_without_evidence_after_a_cut_loop():
    outcome = {"route": "no-evidence", "fast_reply": _reply(200),
               "conversation": [_turn(600, 4096, "MAX_TOKENS")],
               "no_evidence_reply": _reply(210, 800)}
    assert calls(outcome) == [Call(200, 0, False), Call(600, 4096, True), Call(210, 800, False)]


def test_unknown_outcome_format_is_rejected():
    with pytest.raises(ValueError, match="unknown outcome format"):
        calls({"instance_id": "x", "answer": 1})


def test_total_cost_sums_all_instances_or_a_subset(tmp_path):
    path = tmp_path / "outcomes.jsonl"
    records = [
        {"instance_id": "a", "status": "llm", "reply": _reply(200, 500)},
        {"instance_id": "b", "status": "invalid", "reply": _reply(300, 4096, "MAX_TOKENS")},
        {"instance_id": "c", "status": "monosemous", "reply": None},
    ]
    path.write_text("".join(json.dumps(r) + "\n" for r in records))
    calls_by_id = load_calls(path)

    assert total_cost(calls_by_id) == Cost(instances=3, requests=2, input_tokens=500,
                                           thoughts_tokens=4596, cut=1)
    assert total_cost(calls_by_id, ["a", "c"]) == Cost(2, 1, 200, 500, 0)
