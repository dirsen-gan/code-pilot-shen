"""Application configuration loaded from environment / .env file."""
from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # --- Default LLM provider ---
    DEFAULT_LLM_PROVIDER: str = "gemini"

    # --- LLM API keys ---
    GEMINI_API_KEY: str | None = None
    CLAUDE_API_KEY: str | None = None
    OPENAI_API_KEY: str | None = None

    # --- Optional base URLs (relay / proxy stations). Leave empty for official endpoints. ---
    GEMINI_BASE_URL: str | None = None
    CLAUDE_BASE_URL: str | None = None
    OPENAI_BASE_URL: str | None = None

    # --- Per-provider default model overrides ---
    CLAUDE_MODEL: str = "gpt-5.4-mini"
    GEMINI_MODEL: str = "gemini-1.5-pro"
    OPENAI_MODEL: str = "gpt-4o-mini"

    # --- Per-agent provider overrides ---
    PROFILER_LLM_PROVIDER: str | None = None
    PLANNER_LLM_PROVIDER: str | None = None
    CODE_AGENT_LLM_PROVIDER: str | None = None
    EVALUATOR_LLM_PROVIDER: str | None = None
    QUIZ_LLM_PROVIDER: str | None = None

    # --- Data layer ---
    # SQLAlchemy async URL. Default: file-backed SQLite at repo root.
    # For MySQL later: "mysql+asyncmy://user:pass@host:3306/code_pilot"
    DATABASE_URL: str = "sqlite+aiosqlite:///./code_pilot.db"
    CHROMA_PERSIST_DIR: str = "./.chroma"
    CHROMA_COLLECTION: str = "code_pilot_kb"

    # --- RAG / Embeddings ---
    # OpenAI-compatible embedding endpoint; uses OPENAI_BASE_URL + OPENAI_API_KEY.
    EMBEDDING_API_KEY: str | None = None
    EMBEDDING_BASE_URL: str | None = None
    EMBEDDING_MODEL: str = "text-embedding-v3"
    RAG_TOP_K: int = 4
    RAG_ENABLED: bool = True

    # --- Grok web-search fallback (used by ContentAgent when local RAG misses) ---
    # OpenAI-compatible relay (e.g. openclaudecode.cn) — `grok-4.20-fast` and
    # similar models browse the web automatically and emit reasoning_content
    # alongside the final answer.
    GROK_API_KEY: str | None = None
    GROK_BASE_URL: str | None = None
    GROK_MODEL: str = "grok-4.20-fast"

    # If the best RAG hit's score (cosine similarity, 0-1) is below this
    # threshold we treat the local KB as "no coverage" and fall back to Grok.
    RAG_FALLBACK_THRESHOLD: float = 0.5
    RAG_FALLBACK_ENABLED: bool = True

    # --- Image generation (Volcengine Ark / OpenAI-compatible images API) ---
    ARK_API_KEY: str | None = None
    ARK_BASE_URL: str = "https://ark.cn-beijing.volces.com/api/v3"
    ARK_IMAGE_MODEL: str = "doubao-seedream-5-0-260128"

    # --- Agent conversational memory ---
    # How many (user, assistant) pairs to inject as history when calling
    # ContentAgent / EvaluatorAgent. 0 disables memory entirely.
    AGENT_HISTORY_PAIRS: int = 5

    # --- Auth ---
    # MUST be ≥32 bytes for HS256 (RFC 7518 §3.2). Override in .env in production
    # — leaking this lets anyone forge tokens for any user.
    JWT_SECRET: str = "dev-secret-change-this-in-production-please-12345"

    # --- Admin ---
    ADMIN_USERNAME: str = "admin"
    ADMIN_PASSWORD: str = "admin123"

    # --- HTTP / CORS ---
    CORS_ORIGINS: str = "http://localhost:5173,http://localhost:3000"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=True,
    )

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]


settings = Settings()
