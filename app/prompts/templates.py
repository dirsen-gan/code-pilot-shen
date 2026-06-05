"""Prompt loading & rendering helpers."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml

_PROMPTS_FILE = Path(__file__).parent / "system_prompts.yaml"


@lru_cache(maxsize=1)
def _load_all() -> dict[str, dict[str, str]]:
    with _PROMPTS_FILE.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    if not isinstance(data, dict):
        raise ValueError(f"system_prompts.yaml must be a mapping, got {type(data)}")
    return data


def load_system_prompt(agent_name: str) -> str:
    """Return the `system:` block for an agent, or empty string if missing."""
    section = _load_all().get(agent_name, {})
    return (section or {}).get("system", "").strip()


def render(template: str, **vars: Any) -> str:
    """Lightweight template renderer — supports str.format placeholders."""
    if not vars:
        return template
    return template.format(**vars)


def reload_prompts() -> None:
    """Drop the cached YAML so subsequent loads pick up edits."""
    _load_all.cache_clear()
