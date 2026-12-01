"""Settings read from environment variables or a local .env file."""

from __future__ import annotations

import os
from pathlib import Path

DEFAULT_MODEL = "claude-sonnet-5-5"
DEFAULT_DB = "data/payquery.db"


def load_env(path: str | Path = ".env") -> None:
    """Read KEY=VALUE lines from .env. Real environment variables always win."""
    env_file = Path(path)
    if not env_file.exists():
        return
    for line in env_file.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        if value.strip():
            os.environ.setdefault(key.strip(), value.strip().strip("'\""))


def model_name() -> str:
    return os.environ.get("PAYQUERY_MODEL", DEFAULT_MODEL)


def db_path() -> str:
    return os.environ.get("PAYQUERY_DB", DEFAULT_DB)


def has_api_key() -> bool:
    return bool(os.environ.get("ANTHROPIC_API_KEY"))
