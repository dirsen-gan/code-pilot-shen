"""QuizAgent — generates multiple-choice practice questions for a learning node."""
from __future__ import annotations

from .base_agent import BaseAgent


class QuizAgent(BaseAgent):
    name = "quiz"
    provider_setting = "QUIZ_LLM_PROVIDER"
