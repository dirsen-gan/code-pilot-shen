"""Anthropic Claude adapter using the official `anthropic` SDK."""
from __future__ import annotations

from typing import AsyncIterator

from app.core.config import settings

from .base import BaseLLM


class ClaudeAdapter(BaseLLM):
    provider = "claude"

    def __init__(self, model: str | None = None) -> None:
        if not settings.CLAUDE_API_KEY:
            raise RuntimeError("CLAUDE_API_KEY is not configured")
        from anthropic import AsyncAnthropic

        client_kwargs: dict = {}
        if settings.CLAUDE_BASE_URL:
            # Relay stations typically expect "Authorization: Bearer ..." rather
            # than the Anthropic-native "x-api-key" header — auth_token triggers
            # the Bearer format inside the SDK.
            client_kwargs["auth_token"] = settings.CLAUDE_API_KEY
            client_kwargs["base_url"] = settings.CLAUDE_BASE_URL
        else:
            client_kwargs["api_key"] = settings.CLAUDE_API_KEY
        self._client = AsyncAnthropic(**client_kwargs)
        self._model = model or settings.CLAUDE_MODEL

    async def generate_text(
        self,
        prompt: str,
        *,
        system: str | None = None,
        max_tokens: int = 1024,
        **kwargs,
    ) -> str:
        message = await self._client.messages.create(
            model=self._model,
            max_tokens=max_tokens,
            system=system or "",
            messages=[{"role": "user", "content": prompt}],
            **kwargs,
        )
        parts = []
        for block in message.content:
            text = getattr(block, "text", None)
            if text:
                parts.append(text)
        return "".join(parts)

    async def generate_stream(
        self,
        prompt: str,
        *,
        system: str | None = None,
        max_tokens: int = 1024,
        **kwargs,
    ) -> AsyncIterator[str]:
        async with self._client.messages.stream(
            model=self._model,
            max_tokens=max_tokens,
            system=system or "",
            messages=[{"role": "user", "content": prompt}],
            **kwargs,
        ) as stream:
            async for text in stream.text_stream:
                yield text
