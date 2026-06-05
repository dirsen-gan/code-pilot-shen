"""ContentAgent — multimodal Markdown explainer with RAG-grounded context.

Flow:
1. Retrieve top-k chunks from the local vector store.
2. If the best score < ``RAG_FALLBACK_THRESHOLD``, treat the KB as "not
   covering this topic" and stream a Grok web-search answer instead — with
   a visible banner and a collapsible reasoning trace.
3. Otherwise build the standard RAG-grounded prompt and stream from the
   default LLM.
"""
from __future__ import annotations

import logging
from typing import TYPE_CHECKING, AsyncIterator, Iterable

from app.core.config import settings

from .base_agent import BaseAgent

if TYPE_CHECKING:
    from app.core.llm_gateway.grok_search import GrokSearchAdapter
    from app.db.models import Message
    from app.db.vector_store import Hit

logger = logging.getLogger(__name__)


class ContentAgent(BaseAgent):
    name = "content"
    provider_setting = "CODE_AGENT_LLM_PROVIDER"

    _GROK_SYSTEM = (
        "你是一个面向编程学习者的中文联网搜索助教。用户的问题在本地教材库未找到相关资料，"
        "请联网搜索最新可信的信息，并用中文 Markdown 给出讲解。\n"
        "要求：\n"
        "1. 答案要扎实有依据，引用至少 1~3 个权威来源（官方文档 / 主流博客 / 学术资料），"
        "在文末用 `**参考链接：**` 加粗段落罗列；\n"
        "2. 可以用代码块、表格、数学公式辅助说明；\n"
        "3. 不确定的内容明确说明 \"不确定\"，不要编造数据或链接。"
    )

    def __init__(self, llm=None) -> None:
        super().__init__(llm)
        self._grok: "GrokSearchAdapter | None" = None  # lazy

    # ---------- helpers ----------

    def _retrieve(self, user_input: str) -> list["Hit"]:
        """Top-k RAG hits or [] (fail-open: empty store, embedding API down)."""
        if not settings.RAG_ENABLED:
            return []
        from app.db.vector_store import vector_store

        try:
            return vector_store.search(user_input, k=settings.RAG_TOP_K)
        except Exception as exc:  # noqa: BLE001 — intentional fail-open
            logger.warning("RAG retrieval failed, falling back: %s", exc)
            return []

    @staticmethod
    def _rag_quality_ok(hits: list["Hit"]) -> bool:
        if not hits:
            return False
        best = max(h.score for h in hits)
        return best >= settings.RAG_FALLBACK_THRESHOLD

    @staticmethod
    def _build_rag_prompt(user_input: str, hits: list["Hit"]) -> str:
        sources_block = "\n\n".join(
            f"【参考资料 {i + 1}｜{h.metadata.get('filename', '?')}｜score={h.score:.2f}】\n{h.text}"
            for i, h in enumerate(hits)
        )
        return (
            "你将基于下面给出的参考资料回答用户的问题。要求：\n"
            "1. 如果参考资料与问题相关，**优先引用并扩展资料中的内容**，不要仅靠通识凭空回答；\n"
            "2. 如果参考资料与问题不相关或不足，可以基于自身知识回答，但要说明这一点；\n"
            "3. 在讲解末尾另起一段，用 `**已引用：[n][m]…**` 加粗标注实际用到了哪几条资料（务必包含中文冒号和方括号编号）；\n"
            "4. 输出 Markdown，可使用代码块、数学公式、表格、流程图。\n\n"
            f"{sources_block}\n\n---\n\n用户问题：\n{user_input}"
        )

    def _get_grok(self):
        if self._grok is None:
            from app.core.llm_gateway.grok_search import GrokSearchAdapter

            self._grok = GrokSearchAdapter()
        return self._grok

    # build_prompt is still used by run() (non-streaming path) and by tests
    # that expect the base contract — keep its semantics identical to before.
    def build_prompt(self, user_input: str, **ctx) -> str:
        hits = self._retrieve(user_input)
        if not hits:
            return super().build_prompt(user_input, **ctx)
        return self._build_rag_prompt(user_input, hits)

    # ---------- streaming entry point (overrides BaseAgent.stream) ----------

    async def stream(
        self,
        user_input: str,
        *,
        history: Iterable["Message"] | None = None,
        force_grok: bool = False,
        **ctx,
    ) -> AsyncIterator[str]:
        # Manual override: skip RAG entirely and go straight to Grok.
        if force_grok:
            try:
                grok = self._get_grok()
            except Exception as exc:  # noqa: BLE001
                logger.warning("Grok unavailable for forced search: %s", exc)
                yield "> ⚠️ **联网搜索未配置**，已退回本地知识库。\n\n"
            else:
                yield "> 🌐 **用户请求联网搜索**，已跳过本地知识库。\n\n"
                prompt = self._wrap_with_history(user_input, history)
                async for chunk in grok.generate_stream(prompt, system=self._GROK_SYSTEM):
                    yield chunk
                return

        hits = self._retrieve(user_input)

        # Local KB covers it — go through the regular RAG-grounded LLM.
        if self._rag_quality_ok(hits) or not settings.RAG_FALLBACK_ENABLED:
            prompt = self._build_rag_prompt(user_input, hits) if hits else user_input
            prompt = self._wrap_with_history(prompt, history)
            async for chunk in self.llm.generate_stream(prompt, system=self.system_prompt):
                yield chunk
            return

        # Auto fallback: best RAG score below threshold → Grok web search.
        best_score = max((h.score for h in hits), default=0.0)
        try:
            grok = self._get_grok()
        except Exception as exc:  # noqa: BLE001 — Grok unconfigured: degrade
            logger.warning("Grok fallback unavailable, using bare LLM: %s", exc)
            prompt = self._wrap_with_history(user_input, history)
            async for chunk in self.llm.generate_stream(prompt, system=self.system_prompt):
                yield chunk
            return

        yield (
            "> 📚 **本地知识库未覆盖此问题**"
            f"（最高匹配度 {best_score:.2f} < {settings.RAG_FALLBACK_THRESHOLD:.2f}）"
            "，已切换至 **Grok 联网搜索**。\n\n"
        )
        prompt = self._wrap_with_history(user_input, history)
        async for chunk in grok.generate_stream(prompt, system=self._GROK_SYSTEM):
            yield chunk
