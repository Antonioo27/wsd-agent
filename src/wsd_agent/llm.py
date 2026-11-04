"""Calls to the LLM: Gemma 4 26B on the free Gemini API (docs/DECISIONS.md, D-015).

The free API is slow and often answers 500/503/504, so every call goes through:
- a disk cache: a JSONL file, one line per answer the API returned, keyed by
  a hash of (model, generation settings, prompt). The same request is never
  sent twice; errors are never cached, so a failed call is retried by the
  next run;
- a rate limiter shared by all threads: request starts at least
  min_interval seconds apart (2 s = 30 requests per minute, the free limit);
- a token limiter shared by all threads: the input tokens sent in the last
  60 s stay under tokens_per_minute (the free limit is 16,000). The tokens of
  a request are estimated before sending it (estimate_tokens);
- retries: on 5xx, timeouts and network errors wait 2, 4, 8, 16 s; on 429
  (quota exceeded) wait 60 s; other 4xx errors (a wrong request) are raised;
- a thread pool for concurrent requests (generate_many).

Gemma 4 reasons before answering ("thinking") unless thinking_level is
MINIMAL; the only other value the API accepts for it is HIGH, the default.
With HIGH, max_output_tokens caps the reasoning: when the model hits it, the
call ends with finish_reason MAX_TOKENS and usually no text.
"""

import copy
import hashlib
import json
import math
import threading
import time
from collections import deque
from collections.abc import Callable, Sequence
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass
from pathlib import Path

from google import genai
from google.genai import errors, types

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CACHE = REPO_ROOT / "cache/llm.jsonl"
THINKING_LEVELS = ("MINIMAL", "HIGH")
# Measured on the dev set: 3.55-5.0 characters per Gemma token for the direct
# prompts (median 4.2). 3.5 never underestimates them.
CHARS_PER_TOKEN = 3.5


def estimate_tokens(text: str) -> int:
    """Input tokens of text, rounded up so as to never underestimate them."""
    return math.ceil(len(text) / CHARS_PER_TOKEN)


@dataclass(frozen=True)
class LLMConfig:
    """Generation settings. All of them are part of the cache key."""

    model: str = "gemma-4-26b-a4b-it"
    temperature: float = 0.0
    thinking_level: str = "MINIMAL"
    max_output_tokens: int | None = None

    def __post_init__(self):
        if self.thinking_level not in THINKING_LEVELS:
            raise ValueError(f"thinking_level must be one of {THINKING_LEVELS}")


@dataclass(frozen=True)
class LLMReply:
    """What one call returned; text is None if every attempt failed."""

    text: str | None
    finish_reason: str | None = None
    prompt_tokens: int | None = None
    thoughts_tokens: int | None = None
    latency: float | None = None  # seconds of the successful attempt (original call if cached)
    attempts: int = 0  # requests sent by this call (0 when cached)
    cached: bool = False


class RateLimiter:
    """Let request starts through at least min_interval seconds apart."""

    def __init__(self, min_interval: float, clock=time.monotonic, sleep=time.sleep):
        self._min_interval = min_interval
        self._clock = clock
        self._sleep = sleep
        self._last = float("-inf")
        self._lock = threading.Lock()

    def wait(self) -> None:
        with self._lock:
            wait = self._min_interval - (self._clock() - self._last)
            if wait > 0:
                self._sleep(wait)
            self._last = self._clock()


class TokenLimiter:
    """Keep the tokens let through in any window of seconds under per_window.

    A request larger than per_window alone waits for an empty window, then goes.
    """

    def __init__(self, per_window: int, window: float = 60.0, clock=time.monotonic, sleep=time.sleep):
        self._per_window = per_window
        self._window = window
        self._clock = clock
        self._sleep = sleep
        self._sent: deque[tuple[float, int]] = deque()  # (time, tokens), oldest first
        self._lock = threading.Lock()

    def wait(self, tokens: int) -> None:
        with self._lock:
            while True:
                now = self._clock()
                while self._sent and self._sent[0][0] <= now - self._window:
                    self._sent.popleft()
                if not self._sent or sum(t for _, t in self._sent) + tokens <= self._per_window:
                    break
                self._sleep(self._sent[0][0] + self._window - now)  # until the oldest leaves
            self._sent.append((self._clock(), tokens))


class LLM:
    def __init__(
        self,
        config: LLMConfig = LLMConfig(),
        cache_path: str | Path = DEFAULT_CACHE,
        client=None,
        min_interval: float = 2.0,
        tokens_per_minute: int = 15_000,
        max_attempts: int = 5,
        timeout: float = 180.0,
        sleep: Callable[[float], None] = time.sleep,
    ):
        """client defaults to genai.Client(), which reads GOOGLE_API_KEY."""
        self.config = config
        self._cache_path = Path(cache_path)
        self._client = client or genai.Client(
            http_options=types.HttpOptions(timeout=int(timeout * 1000))  # ms
        )
        self._limiter = RateLimiter(min_interval, sleep=sleep)
        self._token_limiter = TokenLimiter(tokens_per_minute, sleep=sleep)
        self._max_attempts = max_attempts
        self._sleep = sleep
        self._file_lock = threading.Lock()
        self._cache = self._load_cache()

    def with_config(self, config: LLMConfig) -> "LLM":
        """The same client, cache and rate limiter, with other generation settings.

        Two settings used side by side (e.g. thinking off and on) must share
        the rate limiter, or together they would exceed the free limit.
        """
        other = copy.copy(self)  # shallow: client, cache, limiter and locks are shared
        other.config = config
        return other

    @property
    def limiter(self) -> RateLimiter:
        """The rate limiter, to share with other clients (wsd_agent.chat)."""
        return self._limiter

    @property
    def token_limiter(self) -> TokenLimiter:
        """The token limiter, to share with other clients (wsd_agent.chat)."""
        return self._token_limiter

    def cache_key(self, prompt: str) -> str:
        payload = json.dumps({**asdict(self.config), "prompt": prompt}, sort_keys=True)
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()

    def generate(self, prompt: str) -> LLMReply:
        key = self.cache_key(prompt)
        if key in self._cache:
            return LLMReply(**{**self._cache[key], "attempts": 0}, cached=True)
        reply = self._call(prompt)
        if reply.text is not None:
            self._store(key, reply)
        return reply

    def generate_many(
        self,
        prompts: Sequence[str],
        workers: int = 1,
        on_reply: Callable[[int, LLMReply], None] | None = None,
    ) -> list[LLMReply]:
        """generate() on every prompt with up to workers concurrent requests.

        Replies come back in the order of prompts; on_reply(index, reply) is
        called as each one arrives (e.g. to print progress).
        """

        def work(index: int) -> LLMReply:
            reply = self.generate(prompts[index])
            if on_reply:
                on_reply(index, reply)
            return reply

        with ThreadPoolExecutor(max_workers=workers) as pool:
            return list(pool.map(work, range(len(prompts))))

    def _call(self, prompt: str) -> LLMReply:
        config = types.GenerateContentConfig(
            temperature=self.config.temperature,
            max_output_tokens=self.config.max_output_tokens,
            thinking_config=types.ThinkingConfig(thinking_level=self.config.thinking_level),
        )
        for attempt in range(1, self._max_attempts + 1):
            self._token_limiter.wait(estimate_tokens(prompt))
            self._limiter.wait()
            start = time.monotonic()
            try:
                response = self._client.models.generate_content(
                    model=self.config.model, contents=prompt, config=config
                )
            except errors.APIError as e:
                if e.code != 429 and e.code < 500:
                    raise
                wait = 60 if e.code == 429 else 2**attempt
            except Exception:  # noqa: BLE001 - timeouts and network errors: retry
                wait = 2**attempt
            else:
                return _reply(response, time.monotonic() - start, attempt)
            if attempt < self._max_attempts:
                self._sleep(wait)
        return LLMReply(text=None, attempts=self._max_attempts)

    def _load_cache(self) -> dict[str, dict]:
        if not self._cache_path.exists():
            return {}
        cache = {}
        for line in self._cache_path.read_text(encoding="utf-8").splitlines():
            record = json.loads(line)
            cache[record.pop("key")] = record
        return cache

    def _store(self, key: str, reply: LLMReply) -> None:
        record = {k: v for k, v in asdict(reply).items() if k != "cached"}
        with self._file_lock:
            self._cache[key] = record
            self._cache_path.parent.mkdir(parents=True, exist_ok=True)
            with self._cache_path.open("a", encoding="utf-8") as f:
                f.write(json.dumps({"key": key, **record}, ensure_ascii=False) + "\n")


def _reply(response, latency: float, attempts: int) -> LLMReply:
    """Read text, finish reason and token counts from a generate_content response."""
    candidate = response.candidates[0] if response.candidates else None
    finish = candidate.finish_reason if candidate else None
    usage = response.usage_metadata
    return LLMReply(
        text=response.text or "",  # None when the model wrote no text (e.g. MAX_TOKENS)
        finish_reason=getattr(finish, "name", finish),
        prompt_tokens=usage.prompt_token_count if usage else None,
        thoughts_tokens=usage.thoughts_token_count if usage else None,
        latency=latency,
        attempts=attempts,
    )
