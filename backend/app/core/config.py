import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

BACKEND_ROOT = Path(__file__).resolve().parents[2]

load_dotenv(BACKEND_ROOT / ".env")


def _frontend_origins() -> tuple[str, ...]:
    raw_origins = os.getenv("FRONTEND_ORIGINS")
    if raw_origins:
        return tuple(
            origin.strip()
            for origin in raw_origins.split(",")
            if origin.strip()
        )

    primary_origin = os.getenv("FRONTEND_ORIGIN", "http://localhost:3000")
    origins = [primary_origin]
    for local_origin in (
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ):
        if local_origin not in origins:
            origins.append(local_origin)
    return tuple(origins)


@dataclass(frozen=True)
class Settings:
    openai_api_key: str | None = os.getenv("OPENAI_API_KEY") or None
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
    frontend_origin: str = os.getenv("FRONTEND_ORIGIN", "http://localhost:3000")
    frontend_origins: tuple[str, ...] = _frontend_origins()


settings = Settings()
