"""LangChain chat model for the ReAct deepening (docs/DECISIONS.md, D-018, D-020).

Gemma 4 through langchain-google-genai, which handles native tool calling
(and the thought signatures the API wants back at the next turn), with the
same guarantees as wsd_agent.llm:
- DiskCache: a JSONL file, one line per answer, keyed by a hash of LangChain's
  own cache key: the conversation so far (message ids removed by LangChain)
  and the model settings, tools and tool_choice included. The same request is
  never sent twice; LangChain stores only successful calls;
- SharedRateLimiter: LangChain asks it before every request that is not in
  the cache; it waits on the RateLimiter of an LLM, so the direct-prompt
  calls and the chat calls stay together under the free limit;
- FreeTierChat, the chat model: before every request that is not in the
  cache it also waits on the TokenLimiter of an LLM (16,000 input tokens per
  minute on the free tier), and on a quota error (429) it waits a minute and
  sends the request again, instead of failing.

Retries of server errors are the SDK's (max_retries): they do not pass
through the limiters.
"""

import asyncio
import hashlib
import json
import threading
import time
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

from langchain_core.caches import RETURN_VAL_TYPE, BaseCache
from langchain_core.exceptions import ModelRateLimitError
from langchain_core.load import dumps, loads
from langchain_core.messages import AIMessage, BaseMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from langchain_core.rate_limiters import BaseRateLimiter
from langchain_core.utils.function_calling import convert_to_openai_tool
from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import PrivateAttr

from wsd_agent.llm import (
    REPO_ROOT,
    LLMConfig,
    RateLimiter,
    TokenLimiter,
    estimate_tokens,
)

DEFAULT_CHAT_CACHE = REPO_ROOT / "cache/chat.jsonl"
# The reasoning of the earlier turns goes back to the model with the thought
# signatures and counts as input: measured on the dev set, about 2.3 input
# tokens per reasoning token. 3 never underestimates it.
TOKENS_PER_EARLIER_THOUGHT = 3
QUOTA_ATTEMPTS = 5


class DiskCache(BaseCache):
    """LangChain cache kept in a JSONL file, loaded in memory at start."""

    def __init__(self, path: str | Path = DEFAULT_CHAT_CACHE):
        self._path = Path(path)
        self._lock = threading.Lock()
        self._entries: dict[str, str] = {}
        if self._path.exists():
            for line in self._path.read_text(encoding="utf-8").splitlines():
                record = json.loads(line)
                self._entries[record["key"]] = record["generations"]

    @staticmethod
    def key(prompt: str, llm_string: str) -> str:
        """Hash of the settings and of what the model receives.

        prompt is the conversation serialized by LangChain. Token counts and
        response metadata of earlier answers are dropped: they are not sent to
        the model, and on a cache hit LangChain adds total_cost=0 to them,
        which would change the key of the next turn of a replayed conversation.
        """
        messages = json.loads(prompt)
        for message in messages:
            for field in ("usage_metadata", "response_metadata"):
                message.get("kwargs", {}).pop(field, None)
        canonical = json.dumps(messages, sort_keys=True, ensure_ascii=False)
        return hashlib.sha256(f"{llm_string}\n{canonical}".encode("utf-8")).hexdigest()

    def lookup(self, prompt: str, llm_string: str) -> RETURN_VAL_TYPE | None:
        generations = self._entries.get(self.key(prompt, llm_string))
        if generations is None:
            return None
        # Only the classes LangChain caches for a chat model may be rebuilt.
        return loads(generations, allowed_objects=[ChatGeneration, AIMessage])

    def update(self, prompt: str, llm_string: str, return_val: RETURN_VAL_TYPE) -> None:
        key, generations = self.key(prompt, llm_string), dumps(return_val)
        with self._lock:
            self._entries[key] = generations
            self._path.parent.mkdir(parents=True, exist_ok=True)
            with self._path.open("a", encoding="utf-8") as f:
                f.write(json.dumps({"key": key, "generations": generations}, ensure_ascii=False) + "\n")

    def clear(self, **kwargs: Any) -> None:
        """Forget the entries in memory; the file on disk is left untouched."""
        with self._lock:
            self._entries.clear()

    def __len__(self) -> int:
        return len(self._entries)


class SharedRateLimiter(BaseRateLimiter):
    """LangChain's rate limiter interface over a wsd_agent.llm.RateLimiter."""

    def __init__(self, limiter: RateLimiter):
        self._limiter = limiter

    def acquire(self, *, blocking: bool = True) -> bool:
        self._limiter.wait()  # always blocks: LangChain calls it with blocking=True
        return True

    async def aacquire(self, *, blocking: bool = True) -> bool:
        await asyncio.to_thread(self._limiter.wait)
        return True


def estimate_input_tokens(messages: Sequence[BaseMessage], tools: Sequence[dict] | None) -> int:
    """Input tokens of a request: text, tool calls and tool declarations, plus the
    reasoning of the earlier turns (sent back with the thought signatures)."""
    text = json.dumps(tools or [])
    thoughts = 0
    for message in messages:
        text += message.text
        if isinstance(message, AIMessage):
            text += json.dumps([call["args"] for call in message.tool_calls])
            usage = message.usage_metadata or {}
            thoughts += usage.get("output_token_details", {}).get("reasoning", 0)
    return estimate_tokens(text) + TOKENS_PER_EARLIER_THOUGHT * thoughts


class FreeTierChat(ChatGoogleGenerativeAI):
    """ChatGoogleGenerativeAI under the free-tier token limit, with stable cache keys."""

    _token_limiter: TokenLimiter | None = PrivateAttr(default=None)
    _sleep: Callable[[float], None] = PrivateAttr(default=time.sleep)

    def bind_tools(self, tools: Sequence[Any], **kwargs: Any):
        """bind_tools with the tool schemas in the form the library sends.

        langchain-google-genai 4.4.2 rewrites in place the parameters of a tool
        without arguments ({"properties": {}, "type": "object"} becomes {})
        when it prepares a request. The bound schemas are part of the cache
        key, so after the first request of a process every key changed, and a
        run replayed by a new process missed the cache. Binding the final form
        makes the rewrite a no-op; the request sent is the same.
        """
        schemas = [convert_to_openai_tool(t) for t in tools]
        for schema in schemas:
            if not schema["function"].get("parameters", {}).get("properties"):
                schema["function"]["parameters"] = {}
        return super().bind_tools(schemas, **kwargs)

    def _generate(self, messages: list[BaseMessage], *args: Any, **kwargs: Any) -> ChatResult:
        """Called by LangChain only for requests that are not in the cache."""
        tokens = estimate_input_tokens(messages, kwargs.get("tools"))
        for attempt in range(1, QUOTA_ATTEMPTS + 1):
            if self._token_limiter:
                self._token_limiter.wait(tokens)
            try:
                return super()._generate(messages, *args, **kwargs)
            except ModelRateLimitError:
                if attempt == QUOTA_ATTEMPTS:
                    raise
                self._sleep(60)
        raise AssertionError("unreachable")


def chat_model(
    config: LLMConfig,
    cache: DiskCache,
    limiter: RateLimiter,
    token_limiter: TokenLimiter | None = None,
    timeout: float = 180.0,
    max_retries: int = 6,
    sleep: Callable[[float], None] = time.sleep,
) -> FreeTierChat:
    """The chat model for config (model, temperature, thinking level, max tokens).

    The API key is read from GOOGLE_API_KEY. All settings, timeout and
    max_retries included, are part of the cache key; the limiters are not.
    """
    model = FreeTierChat(
        model=config.model,
        temperature=config.temperature,
        thinking_level=config.thinking_level.lower(),
        max_tokens=config.max_output_tokens,
        timeout=timeout,
        max_retries=max_retries,
        cache=cache,
        rate_limiter=SharedRateLimiter(limiter),
    )
    model._token_limiter = token_limiter
    model._sleep = sleep
    return model
