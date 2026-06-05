"""EvaluatorAgent — diagnostic scoring with RAG-retrieved question bank."""
from __future__ import annotations

from .base_agent import BaseAgent


class EvaluatorAgent(BaseAgent):
    name = "evaluator"
    provider_setting = "EVALUATOR_LLM_PROVIDER"
