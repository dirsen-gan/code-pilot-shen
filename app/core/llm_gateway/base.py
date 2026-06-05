"""Strategy pattern: every LLM adapter implements this BaseLLM contract."""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import AsyncIterator


class BaseLLM(ABC):
    """Abstract LLM interface — all adapters must implement these two methods."""

    provider: str = "base"

    @abstractmethod
    async def generate_text(
        self,
        prompt: str,
        *,
        system: str | None = None,
        **kwargs,
    ) -> str:
        """Return the full response as a single string."""

    @abstractmethod
    async def generate_stream(
        self,
        prompt: str,
        *,
        system: str | None = None,
        **kwargs,
    ) -> AsyncIterator[str]:
        """Yield incremental text chunks as they arrive from the upstream API."""
        if False:
            yield ""  # pragma: no cover — signature hint for type checkers
