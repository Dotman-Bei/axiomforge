# backend/axiomforge/api/config.py
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    gemini_api_key: str = ""
    groq_api_key: str = ""
    gemini_model: str = "gemini-3.5-flash-lite"
    groq_model: str = "openai/gpt-oss-120b"
    db_path: Path = Path("data/axiomforge.db")
    frontend_dist: Path = Path("frontend/dist")
    trust_proxy: bool = False
    llm_rate_limit_rpm: int = 12
    decide_rate_limit_rpm: int = 120


def _parse_bool(raw: str | None, default: bool = False) -> bool:
    if raw is None:
        return default
    return raw.strip().lower() in ("1", "true", "yes", "on")


def _parse_int(raw: str | None, default: int) -> int:
    if raw is None:
        return default
    try:
        val = int(raw.strip())
        return val if val > 0 else default
    except ValueError:
        return default


def load_settings() -> Settings:
    """Load AxiomForge runtime configuration strictly from environment variables."""
    return Settings(
        gemini_api_key=os.environ.get("GEMINI_API_KEY", "").strip(),
        groq_api_key=os.environ.get("GROQ_API_KEY", "").strip(),
        gemini_model=os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite").strip() or "gemini-3.5-flash-lite",
        groq_model=os.environ.get("GROQ_MODEL", "openai/gpt-oss-120b").strip() or "openai/gpt-oss-120b",
        db_path=Path(os.environ.get("AXIOMFORGE_DB_PATH", "data/axiomforge.db")),
        frontend_dist=Path(os.environ.get("AXIOMFORGE_FRONTEND_DIST", "frontend/dist")),
        trust_proxy=_parse_bool(os.environ.get("AXIOMFORGE_TRUST_PROXY"), default=False),
        llm_rate_limit_rpm=_parse_int(os.environ.get("AXIOMFORGE_LLM_RATE_LIMIT_RPM"), default=12),
        decide_rate_limit_rpm=_parse_int(os.environ.get("AXIOMFORGE_DECIDE_RATE_LIMIT_RPM"), default=120),
    )
