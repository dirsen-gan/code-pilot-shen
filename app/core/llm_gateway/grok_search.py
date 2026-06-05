"""Grok web-search adapter.

Streams Grok's reasoning trace (web-search probes, intermediate thoughts)
inside a collapsible <details> block, then the final answer as plain
markdown — same SSE channel, no protocol changes on the frontend.
"""
from __future__ import annotations

from typing import AsyncIterator

from app.core.config import settings

from .base import BaseLLM


class GrokSearchAdapter(BaseLLM):
    provider = "grok_search"

    def __init__(self, model: str | None = None) -> None:
        if not settings.GROK_API_KEY:
            raise RuntimeError("GROK_API_KEY is not configured")
        from openai import AsyncOpenAI

        client_kwargs: dict = {
            "api_key": settings.GROK_API_KEY,
            # Cloudflare WAF on NewAPI relays blocks the OpenAI SDK's default UA;
            # see memory file newapi_relay_ua_block.md.
            "default_headers": {"User-Agent": "curl/8.0.0"},
        }
        if settings.GROK_BASE_URL:
            client_kwargs["base_url"] = settings.GROK_BASE_URL
        self._client = AsyncOpenAI(**client_kwargs)
        self._model = model or settings.GROK_MODEL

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
        # Non-streaming: just collect the streamed output.
        parts: list[str] = []
        async for chunk in self.generate_stream(prompt, system=system, **kwargs):
            parts.append(chunk)
        return "".join(parts)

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

        in_reasoning = False
        in_content = False

        async for chunk in stream:
            if not chunk.choices:
                continue
            delta = chunk.choices[0].delta
            # Grok extends OpenAI's ChoiceDelta with reasoning_content; pydantic
            # exposes extra fields via getattr when extra="allow".
            reasoning = getattr(delta, "reasoning_content", None) or ""
            content = getattr(delta, "content", None) or ""

            if reasoning:
                if not in_reasoning:
                    yield (
                        "\n<details>\n"
                        "<summary>🤔 <strong>Grok 思考过程</strong>（联网搜索中）</summary>\n\n"
                        "```\n"
                    )
                    in_reasoning = True
                yield reasoning

            if content:
                if in_reasoning:
                    yield "\n```\n\n</details>\n\n"
                    in_reasoning = False
                in_content = True
                yield content

        # Edge case: only reasoning, no final content (Grok hung mid-thought).
        if in_reasoning and not in_content:
            yield (
                "\n```\n\n</details>\n\n"
                "*Grok 没有给出最终答案，请重试或换个问法。*\n"
            )
