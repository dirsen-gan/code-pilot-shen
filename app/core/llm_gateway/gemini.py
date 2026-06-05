"""Google Gemini adapter using the official google-generativeai SDK."""
from __future__ import annotations

from typing import AsyncIterator

from app.core.config import settings

from .base import BaseLLM


class GeminiAdapter(BaseLLM):
    provider = "gemini"

    def __init__(self, model: str | None = None) -> None:
        if not settings.GEMINI_API_KEY:
            raise RuntimeError("GEMINI_API_KEY is not configured")
        import google.generativeai as genai

        configure_kwargs: dict = {"api_key": settings.GEMINI_API_KEY}
        if settings.GEMINI_BASE_URL:
            configure_kwargs["client_options"] = {"api_endpoint": settings.GEMINI_BASE_URL}
        genai.configure(**configure_kwargs)
        self._genai = genai
        self._model_name = model or settings.GEMINI_MODEL

    def _build_model(self, system: str | None):
        return self._genai.GenerativeModel(
            model_name=self._model_name,
            system_instruction=system,
        )

    async def generate_text(
        self,
        prompt: str,
        *,
        system: str | None = None,
        **kwargs,
    ) -> str:
        model = self._build_model(system)
        response = await model.generate_content_async(prompt, **kwargs)
        return response.text or ""

    async def generate_stream(
        self,
        prompt: str,
        *,
        system: str | None = None,
        **kwargs,
    ) -> AsyncIterator[str]:
        model = self._build_model(system)
        stream = await model.generate_content_async(prompt, stream=True, **kwargs)
        async for chunk in stream:
            text = getattr(chunk, "text", None)
            if text:
                yield text
