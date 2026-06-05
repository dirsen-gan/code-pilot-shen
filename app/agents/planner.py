"""PlannerAgent — produces a learning-path DAG."""
from __future__ import annotations

from .base_agent import BaseAgent


class PlannerAgent(BaseAgent):
    name = "planner"
    provider_setting = "PLANNER_LLM_PROVIDER"
