"""Settings read from environment variables, with backend/.env as a fallback."""

import os
from dataclasses import dataclass
from pathlib import Path

from backend.keystore import KeyStoreError, decrypt
from database.connection import DATA_FOLDER, DATABASE_PATH

ENV_FILE = Path(__file__).resolve().parent / ".env"


def load_env_file(path=ENV_FILE):
    """Load KEY=value lines. Variables already set in the shell take priority."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip("\"'"))


@dataclass(frozen=True)
class Settings:
    ai_mode: str
    gemini_api_key: str
    gemini_model: str
    reviewer_token: str
    database_path: Path
    upload_folder: Path
    cors_origins: list
    max_upload_bytes: int = 5 * 1024 * 1024
    max_pages: int = 10


def gemini_key():
    """A plain variable if given, otherwise the encrypted one. Empty if unreadable."""
    plain = os.getenv("GEMINI_API_KEY", "")
    encrypted = os.getenv("GEMINI_API_KEY_ENCRYPTED", "")
    if plain or not encrypted:
        return plain
    try:
        return decrypt(encrypted)
    except KeyStoreError:
        return ""


def get_settings():
    mode = os.getenv("AI_MODE", "mock").strip().lower()
    if mode not in ("mock", "gemini"):
        raise RuntimeError("AI_MODE must be 'mock' or 'gemini'.")
    origins = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173")
    return Settings(
        ai_mode=mode,
        gemini_api_key=gemini_key(),
        gemini_model=os.getenv("GEMINI_MODEL", ""),
        reviewer_token=os.getenv("REVIEWER_TOKEN", ""),
        database_path=Path(os.getenv("DATABASE_PATH") or DATABASE_PATH),
        upload_folder=Path(os.getenv("UPLOAD_FOLDER") or DATA_FOLDER / "uploads"),
        cors_origins=[o.strip() for o in origins.split(",") if o.strip()],
    )
