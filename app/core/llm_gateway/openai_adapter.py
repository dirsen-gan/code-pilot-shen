"""OpenAI adapter using the official `openai` SDK (Chat Completions API)."""
from __future__ import annotations

from typing import AsyncIterator

from app.core.config import settings

from .base import BaseLLM


class OpenAIAdapter(BaseLLM):
    provider = "openai"

    def __init__(
        self,
        model: str | None = None,
        *,
        api_key: str | None = None,
        base_url: str | None = None,
        default_headers: dict | None = None,
    ) -> None:
        key = api_key or settings.OPENAI_API_KEY
        if not key:
            raise RuntimeError("OPENAI_API_KEY is not configured")
        from openai import AsyncOpenAI

        client_kwargs: dict = {"api_key": key}
        url = base_url or settings.OPENAI_BASE_URL
        if url:
            client_kwargs["base_url"] = url
        if default_headers:
            client_kwargs["default_headers"] = default_headers
        self._client = AsyncOpenAI(**client_kwargs)
        self._model = model or settings.OPENAI_MODEL

    def _build_messages(self, prompt: str, system: str | None) -> list[dict]:
        msgs: list[dict] = []
        if system:
            msgs.append({"role": "system", "content": system})
        msgs.append({"role": "user", "content": prompt})
        return msgs

    async def generate_text(
        self,
        prompt: str,
        *,
        system: str | None = None,
        **kwargs,
    ) -> str:
        completion = await self._client.chat.completions.create(
            model=self._model,
            messages=self._build_messages(prompt, system),
            **kwargs,
        )
        return completion.choices[0].message.content or ""

    async def generate_stream(
        self,
        prompt: str,
        *,
        system: str | None = None,
        **kwargs,
    ) -> AsyncIterator[str]:
        stream = await self._client.chat.completions.create(
            model=self._model,
            messages=self._build_messages(prompt, system),
            stream=True,
            **kwargs,
        )
        async for chunk in stream:
            delta = chunk.choices[0].delta.content
            if delta:
                yield delta
