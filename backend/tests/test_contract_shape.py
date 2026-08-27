from pathlib import Path

from fastapi.testclient import TestClient

from app.api.schemas import AssistantPayload, LlmNodeCandidate, SuggestedRelation
from app.main import app
from app.services import assistant_parser
from app.services import event_logger


def test_assistant_payload_uses_contract_field_names() -> None:
    payload = AssistantPayload(
        text="Try this candidate.",
        node_candidates=[
            LlmNodeCandidate(
                clientTempId="candidate_1",
                type="question",
                content="What would make this direction more testable?",
                suggestedRelations=[
                    SuggestedRelation(
                        targetNodeId="node_1",
                        relation="expands",
                    )
                ],
            )
        ],
    )

    assert payload.model_dump(mode="json", by_alias=True) == {
        "text": "Try this candidate.",
        "node_candidates": [
            {
                "clientTempId": "candidate_1",
                "type": "question",
                "content": "What would make this direction more testable?",
                "suggestedRelations": [
                    {
                        "targetNodeId": "node_1",
                        "relation": "expands",
                        "label": None,
                    }
                ],
                "rationale": None,
            }
        ],
    }


def test_assistant_parser_filters_ai_authored_idea_candidates() -> None:
    payload, metadata = assistant_parser.parse_assistant_payload(
        """
        {
          "text": "Try one scaffolding step.",
          "node_candidates": [
            {
              "clientTempId": "candidate_1",
              "type": "idea",
              "content": "AI-authored idea that should not become a candidate",
              "suggestedRelations": []
            },
            {
              "clientTempId": "candidate_2",
              "type": "question",
              "content": "What assumption should the designer test next?",
              "suggestedRelations": []
            }
          ]
        }
        """
    )

    assert metadata["assistant_parse_status"] == "json"
    assert [candidate.type for candidate in payload.node_candidates] == ["question"]


def test_mode_switch_reflection_is_not_auto_action_function(
    monkeypatch,
    tmp_path: Path,
) -> None:
    monkeypatch.setattr(event_logger, "SESSION_LOG_DIR", tmp_path)
    client = TestClient(app)

    create_response = client.post("/api/sessions", json={})
    assert create_response.status_code == 200
    session_id = create_response.json()["session_id"]

    response = client.post(
        f"/api/sessions/{session_id}/auto-actions",
        json={
            "mode": "diverge",
            "function": "mode_switch_reflection",
            "trigger": {
                "condition": "divergence_coverage_threshold_reached",
            },
            "graph": {
                "nodes": [],
                "edges": [],
            },
        },
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "REQUEST_VALIDATION_FAILED"


def test_http_exception_uses_contract_error_shape(
    monkeypatch,
    tmp_path: Path,
) -> None:
    monkeypatch.setattr(event_logger, "SESSION_LOG_DIR", tmp_path)
    client = TestClient(app)

    response = client.get("/api/sessions/missing-session/events")

    assert response.status_code == 404
    assert response.json() == {
        "error": {
            "code": "SESSION_NOT_FOUND",
            "message": "Session log does not exist.",
            "details": {"session_id": "missing-session"},
        }
    }
