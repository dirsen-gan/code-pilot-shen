"""Factory that returns a cached BaseLLM instance for a given provider."""
from __future__ import annotations

from typing import Callable

from app.core.config import settings

from .base import BaseLLM


class LLMFactory:
    """Resolve `provider` -> singleton BaseLLM instance.

    Provider strings are case-insensitive: `gemini`, `claude`, `openai`.
    Pass `None` to fall back to ``settings.DEFAULT_LLM_PROVIDER``.
    """

    _cache: dict[str, BaseLLM] = {}
    _builders: dict[str, Callable[[], BaseLLM]] = {}

    @classmethod
    def _registry(cls) -> dict[str, Callable[[], BaseLLM]]:
        if cls._builders:
            return cls._builders

        # Lazy imports — adapters import their SDKs at construction time,
        # so importing the module itself is cheap.
        from .claude import ClaudeAdapter
        from .gemini import GeminiAdapter
        from .grok_search import GrokSearchAdapter
        from .openai_adapter import OpenAIAdapter

        cls._builders = {
            "gemini": GeminiAdapter,
            "claude": ClaudeAdapter,
            "openai": OpenAIAdapter,
            # NewAPI relay (e.g. openclaudecode.cn): OpenAI-compatible protocol,
            # but Cloudflare WAF blocks the OpenAI SDK's default User-Agent —
            # forge a curl UA so requests get through.
            "openai_claude": lambda: OpenAIAdapter(
                model=settings.CLAUDE_MODEL,
                api_key=settings.CLAUDE_API_KEY,
                base_url=settings.CLAUDE_BASE_URL,
                default_headers={"User-Agent": "curl/8.0.0"},
            ),
            "grok_search": GrokSearchAdapter,
        }
        return cls._builders

    @classmethod
    def get(cls, provider: str | None = None) -> BaseLLM:
        key = (provider or settings.DEFAULT_LLM_PROVIDER).lower()
        if key in cls._cache:
            return cls._cache[key]

        registry = cls._registry()
        if key not in registry:
            raise ValueError(
                f"Unknown LLM provider: {key!r}. "
                f"Available: {sorted(registry.keys())}"
            )
        instance = registry[key]()
        cls._cache[key] = instance
        return instance

    @classmethod
    def reset_cache(cls) -> None:
        cls._cache.clear()
