import json
import re
from typing import Any
from uuid import uuid4

from pydantic import ValidationError

from app.api.schemas import AssistantPayload, AutoActionSuggestion


def parse_assistant_payload(raw_text: str) -> tuple[AssistantPayload, dict[str, object]]:
    stripped = raw_text.strip()
    last_error: Exception | None = None
    for candidate in _json_candidates(stripped):
        try:
            data = json.loads(candidate)
            payload = AssistantPayload.model_validate(_normalize_payload(data))
            return payload, {
                "assistant_parse_status": "json",
                "node_candidate_count": len(payload.node_candidates),
            }
        except (json.JSONDecodeError, TypeError, ValueError, ValidationError) as exc:
            last_error = exc

    fallback_text = stripped or "응답을 생성했지만 표시할 텍스트가 비어 있어요."
    return AssistantPayload(text=fallback_text, node_candidates=[]), {
        "assistant_parse_status": "fallback_text",
        "assistant_parse_error": last_error.__class__.__name__ if last_error else "NoJsonObjectFound",
        "node_candidate_count": 0,
    }


def parse_judge_suggestion(raw_text: str) -> AutoActionSuggestion:
    for candidate in _json_candidates(raw_text.strip()):
        try:
            data = json.loads(candidate)
            if isinstance(data, dict):
                return AutoActionSuggestion.model_validate(data)
        except (json.JSONDecodeError, TypeError, ValueError, ValidationError):
            continue
    return AutoActionSuggestion(action=None, reason="parse_failed")


def _json_candidates(text: str) -> list[str]:
    candidates: list[str] = []

    fenced_blocks = re.findall(r"```(?:json)?\s*(.*?)```", text, flags=re.DOTALL)
    candidates.extend(block.strip() for block in fenced_blocks if block.strip())

    if text:
        candidates.append(text)

    first_brace = text.find("{")
    last_brace = text.rfind("}")
    if 0 <= first_brace < last_brace:
        candidates.append(text[first_brace : last_brace + 1])

    return candidates


def _normalize_payload(data: Any) -> dict[str, Any]:
    if isinstance(data, dict) and isinstance(data.get("assistant"), dict):
        data = data["assistant"]
    if not isinstance(data, dict):
        raise ValueError("Assistant response must be a JSON object.")

    normalized = dict(data)
    if "text" not in normalized and "message" in normalized:
        normalized["text"] = normalized["message"]

    if "node_candidates" not in normalized:
        for alias in ("nodeCandidates", "candidates"):
            if alias in normalized:
                normalized["node_candidates"] = normalized[alias]
                break

    if normalized.get("node_candidates") is None:
        normalized["node_candidates"] = []

    normalized["node_candidates"] = _normalize_candidates(
        normalized.get("node_candidates", [])
    )
    return normalized


def _normalize_candidates(value: Any) -> list[Any]:
    if not isinstance(value, list):
        raise ValueError("node_candidates must be a list.")

    candidates: list[Any] = []
    for item in value:
        if not isinstance(item, dict):
            candidates.append(item)
            continue
        candidate = dict(item)
        if str(candidate.get("type", "")).lower() == "idea":
            continue
        # Always assign a session-unique id (the LLM tends to reuse
        # "candidate_1" every response). This lets the downloaded log join a
        # candidate proposal to its later accept/dismiss event, and through the
        # assistant_response_received event, to the message and function that
        # produced it.
        candidate["clientTempId"] = f"cand_{uuid4().hex[:12]}"
        candidate.setdefault("suggestedRelations", [])
        candidates.append(candidate)
    return candidates
