"""Tests for the LangChain chat model's disk cache and shared rate limiter. No API calls."""

from langchain_core.exceptions import ModelRateLimitError
from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from langchain_google_genai import ChatGoogleGenerativeAI

from wsd_agent.chat import (
    TOKENS_PER_EARLIER_THOUGHT,
    DiskCache,
    SharedRateLimiter,
    chat_model,
    estimate_input_tokens,
)
from wsd_agent.llm import LLMConfig, RateLimiter, TokenLimiter, estimate_tokens
from wsd_agent.tools import langchain_tools


class CountingLimiter(RateLimiter):
    def __init__(self):
        super().__init__(0)
        self.calls = 0

    def wait(self):
        self.calls += 1


class RecordingTokenLimiter(TokenLimiter):
    def __init__(self):
        super().__init__(0)
        self.tokens = []

    def wait(self, tokens):
        self.tokens.append(tokens)


def fake(responses, cache, limiter=None):
    return FakeMessagesListChatModel(
        responses=responses, cache=cache,
        rate_limiter=SharedRateLimiter(limiter or CountingLimiter()),
    )


def test_the_same_request_comes_from_the_cache(tmp_path):
    limiter = CountingLimiter()
    model = fake([AIMessage("2"), AIMessage("5")], DiskCache(tmp_path / "chat.jsonl"), limiter)
    assert model.invoke("prompt").text == "2"
    assert model.invoke("prompt").text == "2"  # the fake would answer "5" next
    assert limiter.calls == 1  # cache hits do not wait on the limiter
    assert model.invoke("another prompt").text == "5"


def test_cache_survives_a_new_process(tmp_path):
    fake([AIMessage("2")], DiskCache(tmp_path / "chat.jsonl")).invoke("prompt")
    cache = DiskCache(tmp_path / "chat.jsonl")  # read back from the file
    assert len(cache) == 1
    assert fake([AIMessage("9")], cache).invoke("prompt").text == "2"


def test_tool_calls_and_signatures_survive_the_cache(tmp_path):
    call = AIMessage(
        "",
        tool_calls=[{"name": "lesk_overlap", "args": {}, "id": "call-1"}],
        additional_kwargs={"__gemini_function_call_thought_signatures__": {"call-1": "c2lnbmF0dXJl"}},
    )
    fake([call], DiskCache(tmp_path / "chat.jsonl")).invoke("prompt")
    cached = fake([AIMessage("9")], DiskCache(tmp_path / "chat.jsonl")).invoke("prompt")
    assert cached.tool_calls == call.tool_calls
    assert cached.additional_kwargs == call.additional_kwargs


def test_a_conversation_is_cached_turn_by_turn(tmp_path):
    cache = DiskCache(tmp_path / "chat.jsonl")
    turn1 = [HumanMessage("prompt")]
    call = fake([AIMessage("", tool_calls=[{"name": "sense_frequency", "args": {}, "id": "c1"}])],
                cache).invoke(turn1)
    turn2 = [*turn1, call, ToolMessage("1: 61, 2: 31", tool_call_id="c1")]
    assert fake([AIMessage("1")], cache).invoke(turn2).text == "1"
    # Replayed: both turns from the cache, although the replayed first answer
    # carries the total_cost=0 that LangChain adds on a cache hit.
    again = fake([AIMessage("9")], cache)
    replay = again.invoke(turn1)
    assert again.invoke([*turn1, replay, ToolMessage("1: 61, 2: 31", tool_call_id="c1")]).text == "1"


def test_chat_model_settings(tmp_path, monkeypatch):
    monkeypatch.setenv("GOOGLE_API_KEY", "test")
    limiter = RateLimiter(2.0)
    config = LLMConfig(thinking_level="HIGH", max_output_tokens=4096)
    model = chat_model(config, DiskCache(tmp_path / "chat.jsonl"), limiter)
    assert (model.model, model.temperature, model.max_output_tokens) == ("gemma-4-26b-a4b-it", 0.0, 4096)
    assert model.thinking_level == "high"
    assert model.rate_limiter._limiter is limiter
    assert "test" not in model._get_llm_string()  # the API key is not part of the cache key


def test_bound_tool_schemas_survive_a_request(tmp_path, monkeypatch):
    # langchain-google-genai rewrites the schemas of tools without arguments
    # in place when it prepares a request: the cache key must not change.
    monkeypatch.setenv("GOOGLE_API_KEY", "test")
    model = chat_model(LLMConfig(), DiskCache(tmp_path / "chat.jsonl"), RateLimiter(0))
    bound = model.bind_tools(langchain_tools(None), tool_choice="any")
    key = bound.bound._get_llm_string(**bound.kwargs)
    model._prepare_request([HumanMessage("prompt")], **bound.kwargs)
    assert bound.bound._get_llm_string(**bound.kwargs) == key


def test_quota_errors_wait_a_minute_and_retry(tmp_path, monkeypatch):
    monkeypatch.setenv("GOOGLE_API_KEY", "test")
    outcomes = [ModelRateLimitError("429"), ChatResult(generations=[ChatGeneration(message=AIMessage("2"))])]

    def api(self, messages, *args, **kwargs):
        outcome = outcomes.pop(0)
        if isinstance(outcome, Exception):
            raise outcome
        return outcome

    monkeypatch.setattr(ChatGoogleGenerativeAI, "_generate", api)
    tokens, sleeps = RecordingTokenLimiter(), []
    model = chat_model(LLMConfig(), DiskCache(tmp_path / "chat.jsonl"), CountingLimiter(),
                       tokens, sleep=sleeps.append)
    assert model.invoke("p" * 70).text == "2"
    assert model.invoke("p" * 70).text == "2"  # from the cache: no wait
    assert sleeps == [60]
    assert tokens.tokens == [estimate_tokens("[]" + "p" * 70)] * 2  # the request and its retry


def test_estimate_counts_the_earlier_reasoning():
    call = AIMessage("", tool_calls=[{"name": "related_senses", "args": {"sense": 2}, "id": "c1"}],
                     usage_metadata={"input_tokens": 500, "output_tokens": 100, "total_tokens": 600,
                                     "output_token_details": {"reasoning": 90}})
    messages = [HumanMessage("prompt"), call, ToolMessage("Sense 2: ...", tool_call_id="c1")]
    text = "[]" + "prompt" + '[{"sense": 2}]' + "Sense 2: ..."
    assert estimate_input_tokens(messages, None) == estimate_tokens(text) + TOKENS_PER_EARLIER_THOUGHT * 90
