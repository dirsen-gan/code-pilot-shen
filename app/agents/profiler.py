"""ProfilerAgent — builds a structured learner profile."""
from __future__ import annotations

from .base_agent import BaseAgent


class ProfilerAgent(BaseAgent):
    name = "profiler"
    provider_setting = "PROFILER_LLM_PROVIDER"
