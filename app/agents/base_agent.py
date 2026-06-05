"""Base class for all multi-agent business logic."""
from __future__ import annotations

from typing import TYPE_CHECKING, AsyncIterator, Iterable

from app.core.config import settings
from app.core.llm_gateway import BaseLLM, LLMFactory
from app.prompts import load_system_prompt, render

if TYPE_CHECKING:
    from app.db.models import Message


class BaseAgent:
    """Common scaffold:
    - resolves which LLM provider to use (via .env per-agent override → DEFAULT)
    - loads its system prompt from prompts/system_prompts.yaml using ``name``
    - provides default ``run`` (full text) and ``stream`` (chunked) methods
    - optionally prepends a transcript of recent (user, assistant) turns so
      the agent has conversational memory across requests
    """

    name: str = "base"
    # Name of the Settings field that overrides the default provider for this agent.
    provider_setting: str | None = None

    def __init__(self, llm: BaseLLM | None = None) -> None:
        self.llm = llm or LLMFactory.get(self._resolve_provider())
        self.system_prompt = load_system_prompt(self.name)

    def _resolve_provider(self) -> str | None:
        if self.provider_setting:
            value = getattr(settings, self.provider_setting, None)
            if value:
                return value
        return None  # falls back to settings.DEFAULT_LLM_PROVIDER inside the factory

    def build_prompt(self, user_input: str, **ctx) -> str:
        """Subclasses can override to inject retrieval context or formatting."""
        if ctx:
            return render(user_input, **ctx)
        return user_input

    @staticmethod
    def _format_history(messages: Iterable["Message"]) -> str:
        """Render Message rows into a transcript block prepended to the prompt.

        Order must already be chronological (oldest first); see
        ``repository.recent_message_pairs``.
        """
        lines: list[str] = []
        for m in messages:
            speaker = "用户" if m.role == "user" else "助教"
            lines.append(f"[{speaker}]: {m.content}")
        if not lines:
            return ""
        body = "\n\n".join(lines)
        return (
            "以下是你与该用户**之前的对话历史**（从旧到新），仅作记忆参考，"
            "不要重复其中已经讲过的内容；当前用户问题在最末尾。\n\n"
            f"{body}\n\n---\n\n"
        )

    def _wrap_with_history(self, prompt: str, history: Iterable["Message"] | None) -> str:
        if not history:
            return prompt
        block = self._format_history(history)
        if not block:
            return prompt
        return block + prompt

    async def run(
        self,
        user_input: str,
        *,
        history: Iterable["Message"] | None = None,
        **ctx,
    ) -> str:
        prompt = self.build_prompt(user_input, **ctx)
        prompt = self._wrap_with_history(prompt, history)
        return await self.llm.generate_text(prompt, system=self.system_prompt)

    async def stream(
        self,
        user_input: str,
        *,
        history: Iterable["Message"] | None = None,
        **ctx,
    ) -> AsyncIterator[str]:
        prompt = self.build_prompt(user_input, **ctx)
        prompt = self._wrap_with_history(prompt, history)
        async for chunk in self.llm.generate_stream(prompt, system=self.system_prompt):
            yield chunk
