from datetime import UTC, datetime
import json
import logging
import os
from pathlib import Path
from typing import Any
from uuid import uuid4

from pydantic import BaseModel

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parents[3]

# On serverless hosts (e.g. Vercel) the filesystem is read-only and instances
# are stateless, so disk-based session logs cannot be relied on. In that mode
# the frontend owns the canonical log and downloads it at session end, so the
# backend just needs to avoid crashing on file writes / existence checks.
#   PERSIST_SESSION_LOGS=0  -> stateless mode (no disk writes, no existence gate)
#   SESSION_LOG_DIR=/tmp/...  -> override the writable log directory
# Vercel sets VERCEL=1 automatically; default to stateless there so a missing
# env var can never cause a read-only-filesystem crash.
_on_serverless = bool(os.getenv("VERCEL") or os.getenv("AWS_LAMBDA_FUNCTION_NAME"))
_persist_default = "0" if _on_serverless else "1"
_PERSIST_LOGS = os.getenv("PERSIST_SESSION_LOGS", _persist_default).strip().lower() not in (
    "0",
    "false",
    "no",
    "off",
    "",
)
_LOG_DIR_OVERRIDE = os.getenv("SESSION_LOG_DIR")
SESSION_LOG_DIR = (
    Path(_LOG_DIR_OVERRIDE) if _LOG_DIR_OVERRIDE else PROJECT_ROOT / "data" / "sessions"
)


def session_log_path(session_id: str) -> Path:
    return SESSION_LOG_DIR / f"{session_id}.jsonl"


def session_exists(session_id: str) -> bool:
    # In stateless mode there is no durable log to check against; treat every
    # session id as valid so the API keeps working across serverless instances.
    if not _PERSIST_LOGS:
        return True
    return session_log_path(session_id).exists()


async def append_event(
    session_id: str,
    event_type: str,
    *,
    payload: dict[str, Any] | None = None,
    timestamp: datetime | None = None,
    elapsed_seconds: int | None = None,
) -> dict[str, Any]:
    logged_at = datetime.now(UTC)
    event = {
        "event_id": str(uuid4()),
        "session_id": session_id,
        "event_type": event_type,
        "timestamp": _to_json_value(timestamp or logged_at),
        "elapsed_seconds": elapsed_seconds,
        "logged_at": _to_json_value(logged_at),
        "payload": _to_json_value(payload or {}),
    }

    if _PERSIST_LOGS:
        try:
            SESSION_LOG_DIR.mkdir(parents=True, exist_ok=True)
            with session_log_path(session_id).open("a", encoding="utf-8") as file:
                file.write(json.dumps(event, ensure_ascii=False) + "\n")
        except OSError as exc:
            # Read-only/ephemeral filesystem: keep the request alive. The
            # frontend log download remains the source of truth.
            logger.warning("session log write skipped: %s", exc)

    return event


async def read_events(session_id: str) -> list[dict[str, Any]]:
    path = session_log_path(session_id)
    if not path.exists():
        return []

    events: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                events.append(json.loads(line))
    return events


def _to_json_value(value: Any) -> Any:
    if isinstance(value, BaseModel):
        return value.model_dump(mode="json", by_alias=True, exclude_none=True)
    if isinstance(value, datetime):
        return value.isoformat().replace("+00:00", "Z")
    if isinstance(value, dict):
        return {key: _to_json_value(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_to_json_value(item) for item in value]
    return value
