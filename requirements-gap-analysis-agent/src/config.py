"""Runtime configuration loaded from environment variables."""

from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    """Application settings."""

    openai_api_key: str | None
    openai_model: str
    llm_temperature: float = 0.0
    enable_deterministic_fallback: bool = True

    @classmethod
    def from_env(cls) -> "Settings":
        """Load settings from the current process environment and .env."""
        load_dotenv()
        api_key = os.getenv("OPENAI_API_KEY") or None
        model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
        fallback_raw = os.getenv("ENABLE_DETERMINISTIC_FALLBACK", "true").lower()
        return cls(
            openai_api_key=api_key,
            openai_model=model,
            enable_deterministic_fallback=fallback_raw not in {"0", "false", "no"},
        )
