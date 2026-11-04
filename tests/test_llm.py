"""Tests for the LLM client: cache, retries, rate limit. No API calls: a fake client."""

from types import SimpleNamespace

import pytest
from google.genai import errors, types

from wsd_agent.llm import LLM, LLMConfig, RateLimiter, TokenLimiter, estimate_tokens


def response(text, finish=types.FinishReason.STOP, thoughts=None):
    return SimpleNamespace(
        text=text,
        candidates=[SimpleNamespace(finish_reason=finish)],
        usage_metadata=SimpleNamespace(prompt_token_count=120, thoughts_token_count=thoughts),
    )


def api_error(code):
    cls = errors.ServerError if code >= 500 else errors.ClientError
    return cls(code, {"error": {"code": code, "message": "test", "status": "TEST"}})


class FakeClient:
    """Returns (or raises) the given outcomes in order, recording every request."""

    def __init__(self, *outcomes):
        self.outcomes = list(outcomes)
        self.requests = []
        self.models = self

    def generate_content(self, model, contents, config):
        self.requests.append((model, contents, config))
        outcome = self.outcomes.pop(0)
        if isinstance(outcome, Exception):
            raise outcome
        return outcome


def make_llm(tmp_path, client, config=LLMConfig(), sleeps=None):
    return LLM(
        config,
        cache_path=tmp_path / "llm.jsonl",
        client=client,
        min_interval=0,
        sleep=(sleeps.append if sleeps is not None else lambda s: None),
    )


def test_request_settings(tmp_path):
    client = FakeClient(response("2"))
    reply = make_llm(tmp_path, client).generate("prompt")
    assert (reply.text, reply.attempts, reply.cached) == ("2", 1, False)
    assert reply.finish_reason == "STOP" and reply.prompt_tokens == 120
    model, contents, config = client.requests[0]
    assert (model, contents) == ("gemma-4-26b-a4b-it", "prompt")
    assert config.temperature == 0
    assert config.thinking_config.thinking_level == types.ThinkingLevel.MINIMAL


def test_cache_survives_a_new_client(tmp_path):
    make_llm(tmp_path, FakeClient(response("2"))).generate("prompt")
    client = FakeClient()  # any request would fail: no outcomes left
    reply = make_llm(tmp_path, client).generate("prompt")
    assert (reply.text, reply.cached, reply.attempts) == ("2", True, 0)
    assert client.requests == []


def test_cache_key_depends_on_settings(tmp_path):
    make_llm(tmp_path, FakeClient(response("2"))).generate("prompt")
    client = FakeClient(response("5", thoughts=800))
    high = LLMConfig(thinking_level="HIGH", max_output_tokens=4096)
    reply = make_llm(tmp_path, client, high).generate("prompt")
    assert (reply.text, reply.cached, reply.thoughts_tokens) == ("5", False, 800)
    assert client.requests[0][2].max_output_tokens == 4096


def test_retries_server_errors_and_timeouts_with_backoff(tmp_path):
    sleeps = []
    client = FakeClient(api_error(500), TimeoutError(), api_error(504), response("3"))
    reply = make_llm(tmp_path, client, sleeps=sleeps).generate("prompt")
    assert (reply.text, reply.attempts) == ("3", 4)
    assert sleeps == [2, 4, 8]


def test_quota_error_waits_a_minute(tmp_path):
    sleeps = []
    client = FakeClient(api_error(429), response("1"))
    assert make_llm(tmp_path, client, sleeps=sleeps).generate("prompt").text == "1"
    assert sleeps == [60]


def test_bad_request_is_raised(tmp_path):
    with pytest.raises(errors.ClientError):
        make_llm(tmp_path, FakeClient(api_error(400))).generate("prompt")


def test_failures_are_not_cached(tmp_path):
    reply = make_llm(tmp_path, FakeClient(*[api_error(503)] * 5)).generate("prompt")
    assert (reply.text, reply.attempts) == (None, 5)
    client = FakeClient(response("4"))
    assert make_llm(tmp_path, client).generate("prompt").text == "4"
    assert len(client.requests) == 1


def test_reasoning_cut_by_max_tokens_is_an_empty_answer(tmp_path):
    client = FakeClient(response(None, types.FinishReason.MAX_TOKENS, thoughts=4093))
    reply = make_llm(tmp_path, client, LLMConfig(thinking_level="HIGH")).generate("p")
    assert (reply.text, reply.finish_reason, reply.thoughts_tokens) == ("", "MAX_TOKENS", 4093)


def test_generate_many_keeps_the_order(tmp_path):
    prompts = [f"p{i}" for i in range(6)]

    class EchoClient:
        models = None

        def __init__(self):
            self.models = self

        def generate_content(self, model, contents, config):
            return response(contents.upper())

    seen = []
    replies = make_llm(tmp_path, EchoClient()).generate_many(
        prompts, workers=3, on_reply=lambda i, r: seen.append(i)
    )
    assert [r.text for r in replies] == [p.upper() for p in prompts]
    assert sorted(seen) == list(range(6))


def test_rate_limiter_spaces_requests():
    now = [100.0]
    sleeps = []

    def sleep(seconds):
        sleeps.append(seconds)
        now[0] += seconds

    limiter = RateLimiter(2.0, clock=lambda: now[0], sleep=sleep)
    limiter.wait()  # first request: no wait
    now[0] += 0.5
    limiter.wait()
    assert sleeps == [1.5]


def fake_time():
    """A clock and a sleep that advances it, recording the sleeps."""
    now, sleeps = [100.0], []

    def sleep(seconds):
        sleeps.append(seconds)
        now[0] += seconds

    return (lambda: now[0]), sleep, now, sleeps


def test_token_limiter_keeps_a_minute_under_the_limit():
    clock, sleep, now, sleeps = fake_time()
    limiter = TokenLimiter(1000, clock=clock, sleep=sleep)
    limiter.wait(600)
    now[0] += 10
    limiter.wait(400)  # 1000 in the last minute: allowed
    assert sleeps == []
    now[0] += 5
    limiter.wait(300)  # the first 600 must leave the window: 45 s later
    assert sleeps == [45.0]
    # 400 (sent at 110) + 300 (sent at 160) + 800 > 1000: both must leave.
    limiter.wait(800)
    assert sleeps == [45.0, 10.0, 50.0]


def test_a_request_larger_than_the_limit_waits_for_an_empty_window():
    clock, sleep, _, sleeps = fake_time()
    limiter = TokenLimiter(1000, clock=clock, sleep=sleep)
    limiter.wait(100)
    limiter.wait(5000)
    assert sleeps == [60.0]


def test_estimate_tokens_rounds_up():
    assert estimate_tokens("") == 0
    assert estimate_tokens("a" * 7) == 2  # 3.5 characters per token
    assert estimate_tokens("a" * 8) == 3


class RecordingTokenLimiter(TokenLimiter):
    def __init__(self):
        super().__init__(0)
        self.tokens = []

    def wait(self, tokens):
        self.tokens.append(tokens)


def test_requests_wait_on_the_token_limiter(tmp_path):
    llm = make_llm(tmp_path, FakeClient(response("2")))
    llm._token_limiter = RecordingTokenLimiter()
    llm.generate("p" * 70)
    llm.generate("p" * 70)  # from the cache: no wait
    assert llm.token_limiter.tokens == [20]


def test_with_config_shares_cache_and_limiter(tmp_path):
    client = FakeClient(response("2"), response("5"))
    fast = make_llm(tmp_path, client)
    deep = fast.with_config(LLMConfig(thinking_level="HIGH"))
    assert deep._limiter is fast._limiter
    assert deep.token_limiter is fast.token_limiter
    assert (fast.generate("p").text, deep.generate("p").text) == ("2", "5")
    assert fast.generate("p").cached and deep.generate("p").cached
    assert fast.config.thinking_level == "MINIMAL"


def test_unsupported_thinking_level():
    with pytest.raises(ValueError):
        LLMConfig(thinking_level="LOW")
