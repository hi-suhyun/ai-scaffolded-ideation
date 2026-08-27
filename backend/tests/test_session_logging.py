import json
from pathlib import Path

from fastapi.testclient import TestClient

from app.api.schemas import ActivityMetrics, AutoActionSuggestion, RecentEvent
from app.main import app
from app.services import event_logger, sessions


def test_session_flow_writes_jsonl_events(
    monkeypatch,
    tmp_path: Path,
) -> None:
    monkeypatch.setattr(event_logger, "SESSION_LOG_DIR", tmp_path)
    client = TestClient(app)

    create_response = client.post(
        "/api/sessions",
        json={
            "participant_id": "p01",
            "condition": "experimental",
            "initial_graph": {"nodes": [], "edges": []},
        },
    )
    assert create_response.status_code == 200
    session_id = create_response.json()["session_id"]

    event_response = client.post(
        f"/api/sessions/{session_id}/events",
        json={
            "event_type": "node_created",
            "mode": "diverge",
            "payload": {
                "node": {
                    "id": "node_1",
                    "type": "idea",
                    "content": "감상 릴레이 질문",
                }
            },
        },
    )
    assert event_response.status_code == 200

    reflection_response = client.post(
        f"/api/sessions/{session_id}/mode-switch-reflection",
        json={
            "mode": "diverge",
            "suggested_mode": "converge",
            "trigger": {
                "condition": "divergence_coverage_threshold_reached",
                "score_snapshot": {"perspective_coverage": 0.8},
            },
            "graph": {
                "nodes": [
                    {
                        "id": "node_1",
                        "type": "idea",
                        "content": "감상 릴레이 질문",
                    }
                ],
                "edges": [],
            },
        },
    )
    assert reflection_response.status_code == 200
    assert reflection_response.json()["suggested_mode"] == "converge"
    assert reflection_response.json()["requires_user_confirmation"] is True

    events_response = client.get(f"/api/sessions/{session_id}/events")
    assert events_response.status_code == 200
    events = events_response.json()["events"]
    assert [event["event_type"] for event in events] == [
        "session_started",
        "node_created",
        "mode_switch_reflection_requested",
        "mode_switch_suggested",
    ]

    log_path = tmp_path / f"{session_id}.jsonl"
    assert log_path.exists()
    assert len(log_path.read_text(encoding="utf-8").splitlines()) == 4


def test_message_endpoint_returns_parsed_node_candidates(
    monkeypatch,
    tmp_path: Path,
) -> None:
    monkeypatch.setattr(event_logger, "SESSION_LOG_DIR", tmp_path)

    async def fake_generate_chat_reply(**_kwargs: object) -> tuple[str, dict[str, object]]:
        return (
            """
            {
              "text": "이 질문을 노드로 올려볼 수 있어요.",
              "node_candidates": [
                {
                  "clientTempId": "candidate_1",
                  "type": "question",
                  "content": "이 방향의 가장 약한 가정은 무엇일까?",
                  "suggestedRelations": [],
                  "rationale": "현재 아이디어를 점검하는 질문입니다."
                }
              ]
            }
            """,
            {"source": "test"},
        )

    monkeypatch.setattr(sessions.llm, "generate_chat_reply", fake_generate_chat_reply)
    client = TestClient(app)

    create_response = client.post("/api/sessions", json={})
    assert create_response.status_code == 200
    session_id = create_response.json()["session_id"]

    response = client.post(
        f"/api/sessions/{session_id}/messages",
        json={
            "mode": "diverge",
            "message": "더 넓혀줘",
            "attached_nodes": [],
            "graph": {"nodes": [], "edges": []},
            "chat_history": [{"role": "user", "text": "더 넓혀줘"}],
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["assistant"]["text"] == "이 질문을 노드로 올려볼 수 있어요."
    candidates = body["assistant"]["node_candidates"]
    assert len(candidates) == 1
    assert candidates[0]["clientTempId"].startswith("cand_")
    assert candidates[0]["type"] == "question"
    assert candidates[0]["content"] == "이 방향의 가장 약한 가정은 무엇일까?"
    assert candidates[0]["suggestedRelations"] == []
    assert candidates[0]["rationale"] == "현재 아이디어를 점검하는 질문입니다."
    assert body["debug"]["metadata"]["assistant_parse_status"] == "json"


def test_auto_action_judge_receives_design_context(
    monkeypatch,
    tmp_path: Path,
) -> None:
    monkeypatch.setattr(event_logger, "SESSION_LOG_DIR", tmp_path)
    captured_prompt = ""

    async def fake_generate_chat_reply(**_kwargs: object) -> tuple[str, dict[str, object]]:
        return (
            json.dumps({"text": "Keep exploring.", "node_candidates": []}),
            {"source": "test"},
        )

    async def fake_generate_judge_reply(
        *,
        rendered_prompt: str,
    ) -> tuple[str, dict[str, object]]:
        nonlocal captured_prompt
        captured_prompt = rendered_prompt
        return (
            json.dumps(
                {
                    "action": "scamper",
                    "reason": "novelty is low and ideas are repeating",
                },
            ),
            {"source": "test"},
        )

    monkeypatch.setattr(sessions.llm, "generate_chat_reply", fake_generate_chat_reply)
    monkeypatch.setattr(sessions.llm, "generate_judge_reply", fake_generate_judge_reply)
    client = TestClient(app)

    create_response = client.post("/api/sessions", json={})
    assert create_response.status_code == 200
    session_id = create_response.json()["session_id"]

    response = client.post(
        f"/api/sessions/{session_id}/messages",
        json={
            "mode": "diverge",
            "message": "These are starting to feel similar.",
            "attached_nodes": [],
            "graph": {
                "nodes": [
                    {
                        "id": "node_a",
                        "type": "idea",
                        "content": "AI asks a reflection question",
                        "displayNumber": 1,
                    },
                    {
                        "id": "node_b",
                        "type": "idea",
                        "content": "AI asks a follow-up question",
                        "displayNumber": 2,
                    },
                    {
                        "id": "node_c",
                        "type": "idea",
                        "content": "AI asks a deeper question",
                        "displayNumber": 3,
                    },
                    {
                        "id": "node_d",
                        "type": "idea",
                        "content": "AI asks a weekly review question",
                        "displayNumber": 4,
                    },
                ],
                "edges": [],
            },
            "chat_history": [
                {
                    "role": "user",
                    "text": "I keep returning to AI-generated questions.",
                },
                {
                    "role": "user",
                    "text": "These are starting to feel similar.",
                }
            ],
            "activity_metrics": {
                "total_nodes": 4,
                "total_edges": 0,
                "elapsed_seconds": 240,
                "message_count": 2,
                "node_type_counts": {"idea": 4},
                "recent_events": [
                    {"event_type": "node_updated", "elapsed_seconds": 200},
                    {"event_type": "message_sent", "elapsed_seconds": 240},
                ],
            },
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["auto_action_suggestion"] == {
        "action": "scamper",
        "suggested_mode": None,
        "reason": "novelty is low and ideas are repeating",
    }
    assert "Design fixation" in captured_prompt
    assert "Computed Signals" in captured_prompt
    assert "Idea 1 (idea): AI asks a reflection question" in captured_prompt
    assert "Recent Chat" in captured_prompt
    assert "user: I keep returning to AI-generated questions." in captured_prompt
    assert "Fixation risk signal" in captured_prompt


def test_auto_action_judge_gates_blind_spot_until_session_has_enough_context(
    monkeypatch,
    tmp_path: Path,
) -> None:
    monkeypatch.setattr(event_logger, "SESSION_LOG_DIR", tmp_path)

    async def fake_generate_chat_reply(**_kwargs: object) -> tuple[str, dict[str, object]]:
        return (
            json.dumps({"text": "Keep exploring.", "node_candidates": []}),
            {"source": "test"},
        )

    async def fake_generate_judge_reply(**_kwargs: object) -> tuple[str, dict[str, object]]:
        return (
            json.dumps(
                {
                    "action": "blind_spot_check",
                    "reason": "perspectives are narrow",
                },
            ),
            {"source": "test"},
        )

    monkeypatch.setattr(sessions.llm, "generate_chat_reply", fake_generate_chat_reply)
    monkeypatch.setattr(sessions.llm, "generate_judge_reply", fake_generate_judge_reply)
    client = TestClient(app)

    create_response = client.post("/api/sessions", json={})
    assert create_response.status_code == 200
    session_id = create_response.json()["session_id"]

    response = client.post(
        f"/api/sessions/{session_id}/messages",
        json={
            "mode": "diverge",
            "message": "What am I missing?",
            "attached_nodes": [],
            "graph": {
                "nodes": [
                    {
                        "id": f"node_{index}",
                        "type": "idea",
                        "content": f"Idea {index}",
                        "displayNumber": index,
                    }
                    for index in range(1, 5)
                ],
                "edges": [],
            },
            "chat_history": [{"role": "user", "text": "What am I missing?"}],
            "activity_metrics": {
                "total_nodes": 4,
                "total_edges": 0,
                "elapsed_seconds": 240,
                "message_count": 1,
                "node_type_counts": {"idea": 4},
                "recent_events": [
                    {"event_type": "message_sent", "elapsed_seconds": 240},
                ],
            },
        },
    )

    assert response.status_code == 200
    assert response.json()["auto_action_suggestion"] == {
        "action": None,
        "suggested_mode": None,
        "reason": "blind_spot_check skipped: fewer than 5 nodes",
    }


def test_auto_action_judge_gates_scamper_until_session_has_enough_context(
    monkeypatch,
    tmp_path: Path,
) -> None:
    monkeypatch.setattr(event_logger, "SESSION_LOG_DIR", tmp_path)

    async def fake_generate_chat_reply(**_kwargs: object) -> tuple[str, dict[str, object]]:
        return (
            json.dumps({"text": "Keep exploring.", "node_candidates": []}),
            {"source": "test"},
        )

    async def fake_generate_judge_reply(**_kwargs: object) -> tuple[str, dict[str, object]]:
        return (
            json.dumps(
                {
                    "action": "scamper",
                    "reason": "novelty is low",
                },
            ),
            {"source": "test"},
        )

    monkeypatch.setattr(sessions.llm, "generate_chat_reply", fake_generate_chat_reply)
    monkeypatch.setattr(sessions.llm, "generate_judge_reply", fake_generate_judge_reply)
    client = TestClient(app)

    create_response = client.post("/api/sessions", json={})
    assert create_response.status_code == 200
    session_id = create_response.json()["session_id"]

    response = client.post(
        f"/api/sessions/{session_id}/messages",
        json={
            "mode": "diverge",
            "message": "Can we reframe this?",
            "attached_nodes": [],
            "graph": {
                "nodes": [
                    {
                        "id": f"node_{index}",
                        "type": "idea",
                        "content": f"Idea {index}",
                        "displayNumber": index,
                    }
                    for index in range(1, 4)
                ],
                "edges": [],
            },
            "chat_history": [
                {"role": "user", "text": "Can we reframe this?"},
                {"role": "user", "text": "Something feels repetitive."},
            ],
            "activity_metrics": {
                "total_nodes": 3,
                "total_edges": 0,
                "elapsed_seconds": 240,
                "message_count": 2,
                "node_type_counts": {"idea": 3},
                "recent_events": [
                    {"event_type": "message_sent", "elapsed_seconds": 240},
                ],
            },
        },
    )

    assert response.status_code == 200
    assert response.json()["auto_action_suggestion"] == {
        "action": None,
        "suggested_mode": None,
        "reason": "scamper skipped: fewer than 4 nodes",
    }


def test_auto_action_judge_surfaces_mode_switch_when_phase_saturated(
    monkeypatch,
    tmp_path: Path,
) -> None:
    monkeypatch.setattr(event_logger, "SESSION_LOG_DIR", tmp_path)

    async def fake_generate_chat_reply(**_kwargs: object) -> tuple[str, dict[str, object]]:
        return (
            json.dumps({"text": "Noted.", "node_candidates": []}),
            {"source": "test"},
        )

    async def fake_generate_judge_reply(**_kwargs: object) -> tuple[str, dict[str, object]]:
        return (
            json.dumps(
                {
                    "action": "mode_switch",
                    "suggested_mode": "converge",
                    "reason": "diverge phase looks saturated",
                },
            ),
            {"source": "test"},
        )

    monkeypatch.setattr(sessions.llm, "generate_chat_reply", fake_generate_chat_reply)
    monkeypatch.setattr(sessions.llm, "generate_judge_reply", fake_generate_judge_reply)
    client = TestClient(app)

    session_id = client.post("/api/sessions", json={}).json()["session_id"]

    response = client.post(
        f"/api/sessions/{session_id}/messages",
        json={
            "mode": "diverge",
            "message": "Which of these should we pursue?",
            "attached_nodes": [],
            "graph": {
                "nodes": [
                    {
                        "id": f"node_{index}",
                        "type": "idea",
                        "content": f"Idea {index}",
                        "displayNumber": index,
                    }
                    for index in range(1, 8)
                ],
                "edges": [],
            },
            "chat_history": [
                {"role": "user", "text": "Which of these should we pursue?"},
            ],
            "activity_metrics": {
                "total_nodes": 7,
                "total_edges": 0,
                "elapsed_seconds": 600,
                "message_count": 4,
                "node_type_counts": {"idea": 7},
                "recent_events": [
                    {"event_type": "message_sent", "elapsed_seconds": 600},
                ],
            },
        },
    )

    assert response.status_code == 200
    assert response.json()["auto_action_suggestion"] == {
        "action": "mode_switch",
        "suggested_mode": "converge",
        "reason": "diverge phase looks saturated",
    }


def test_auto_action_judge_skips_during_auto_action_cooldown(
    monkeypatch,
    tmp_path: Path,
) -> None:
    monkeypatch.setattr(event_logger, "SESSION_LOG_DIR", tmp_path)
    judge_called = False

    async def fake_generate_chat_reply(**_kwargs: object) -> tuple[str, dict[str, object]]:
        return (
            json.dumps({"text": "Keep exploring.", "node_candidates": []}),
            {"source": "test"},
        )

    async def fake_generate_judge_reply(**_kwargs: object) -> tuple[str, dict[str, object]]:
        nonlocal judge_called
        judge_called = True
        return (json.dumps({"action": "scamper", "reason": "test"}), {"source": "test"})

    monkeypatch.setattr(sessions.llm, "generate_chat_reply", fake_generate_chat_reply)
    monkeypatch.setattr(sessions.llm, "generate_judge_reply", fake_generate_judge_reply)
    client = TestClient(app)

    create_response = client.post("/api/sessions", json={})
    assert create_response.status_code == 200
    session_id = create_response.json()["session_id"]

    response = client.post(
        f"/api/sessions/{session_id}/messages",
        json={
            "mode": "diverge",
            "message": "Next?",
            "attached_nodes": [],
            "graph": {
                "nodes": [
                    {
                        "id": f"node_{index}",
                        "type": "idea",
                        "content": f"Idea {index}",
                        "displayNumber": index,
                    }
                    for index in range(1, 6)
                ],
                "edges": [],
            },
            "chat_history": [{"role": "user", "text": "Next?"}],
            "activity_metrics": {
                "total_nodes": 5,
                "total_edges": 0,
                "elapsed_seconds": 260,
                "message_count": 2,
                "node_type_counts": {"idea": 5},
                "recent_events": [
                    {"event_type": "auto_action_triggered", "elapsed_seconds": 150},
                    {"event_type": "message_sent", "elapsed_seconds": 260},
                ],
            },
        },
    )

    assert response.status_code == 200
    assert response.json()["auto_action_suggestion"] == {
        "action": None,
        "suggested_mode": None,
        "reason": "judge skipped: auto action cooldown",
    }
    assert judge_called is False


def test_auto_action_gate_allows_different_function_after_common_cooldown() -> None:
    metrics = ActivityMetrics(
        total_nodes=6,
        total_edges=0,
        elapsed_seconds=500,
        message_count=3,
        node_type_counts={"idea": 6},
        recent_events=[
            RecentEvent(
                event_type="auto_action_triggered",
                elapsed_seconds=300,
                function="scamper",
            ),
        ],
    )
    suggestion = AutoActionSuggestion(
        action="blind_spot_check",
        reason="missing failure states",
    )

    result = sessions._apply_auto_action_gate(suggestion, metrics, "diverge")

    assert result == suggestion


def test_auto_action_gate_blocks_same_function_cooldown() -> None:
    metrics = ActivityMetrics(
        total_nodes=6,
        total_edges=0,
        elapsed_seconds=500,
        message_count=3,
        node_type_counts={"idea": 6},
        recent_events=[
            RecentEvent(
                event_type="auto_action_triggered",
                elapsed_seconds=300,
                function="blind_spot_check",
            ),
        ],
    )
    suggestion = AutoActionSuggestion(
        action="blind_spot_check",
        reason="missing failure states",
    )

    result = sessions._apply_auto_action_gate(suggestion, metrics, "diverge")

    assert result == AutoActionSuggestion(
        action=None,
        reason="blind_spot_check skipped: cooldown",
    )


def test_message_endpoint_surfaces_llm_errors(
    monkeypatch,
    tmp_path: Path,
) -> None:
    monkeypatch.setattr(event_logger, "SESSION_LOG_DIR", tmp_path)

    async def fake_generate_chat_reply(**_kwargs: object) -> tuple[str, dict[str, object]]:
        raise sessions.llm.LlmGenerationError("AuthenticationError", "bad key")

    monkeypatch.setattr(sessions.llm, "generate_chat_reply", fake_generate_chat_reply)
    client = TestClient(app)

    create_response = client.post("/api/sessions", json={})
    assert create_response.status_code == 200
    session_id = create_response.json()["session_id"]

    response = client.post(
        f"/api/sessions/{session_id}/messages",
        json={
            "mode": "diverge",
            "message": "더 넓혀줘",
            "attached_nodes": [],
            "graph": {"nodes": [], "edges": []},
            "chat_history": [{"role": "user", "text": "더 넓혀줘"}],
        },
    )

    assert response.status_code == 502
    assert response.json()["error"] == {
        "code": "LLM_REQUEST_FAILED",
        "message": "OpenAI request failed: AuthenticationError. bad key",
        "details": {
            "error_type": "AuthenticationError",
            "reason": "bad key",
            "model": sessions.llm.settings.openai_model,
        },
    }


def test_scamper_response_hides_lens_selection_and_raw_node_ids(
    monkeypatch,
    tmp_path: Path,
) -> None:
    monkeypatch.setattr(event_logger, "SESSION_LOG_DIR", tmp_path)

    async def fake_generate_action_reply(**_kwargs: object) -> tuple[str, dict[str, object]]:
        lens_selection = (
            "Rearrange / Reverse "
            "\ub80c\uc988\ub97c \uc120\ud0dd\ud588\uc2b5\ub2c8\ub2e4."
        )
        payload = {
            "text": (
                f"{lens_selection} node_a(first reflection) and "
                "node_b(later AI question) swap order?"
            ),
            "node_candidates": [
                {
                    "clientTempId": "candidate_1",
                    "type": "question",
                    "content": "What if node_a and node_b swap order?",
                    "suggestedRelations": [
                        {
                            "targetNodeId": "node_a",
                            "relation": "reframes",
                        }
                    ],
                    "rationale": "Challenges the sequence assumption in node_a.",
                }
            ],
        }
        return (
            json.dumps(payload, ensure_ascii=False),
            {"source": "test"},
        )

    monkeypatch.setattr(sessions.llm, "generate_action_reply", fake_generate_action_reply)
    client = TestClient(app)

    create_response = client.post("/api/sessions", json={})
    assert create_response.status_code == 200
    session_id = create_response.json()["session_id"]

    response = client.post(
        f"/api/sessions/{session_id}/auto-actions",
        json={
            "mode": "diverge",
            "function": "scamper",
            "trigger": {
                "condition": "low_novelty",
                "reason": "Ideas are repeating.",
                "related_node_ids": ["node_a", "node_b"],
            },
            "graph": {
                "nodes": [
                    {
                        "id": "node_a",
                        "type": "idea",
                        "content": "First reflection",
                        "displayNumber": 1,
                    },
                    {
                        "id": "node_b",
                        "type": "idea",
                        "content": "Later AI question",
                        "displayNumber": 3,
                    },
                ],
                "edges": [
                    {
                        "id": "edge_a_b",
                        "source": "node_a",
                        "target": "node_b",
                        "relation": "expands",
                    }
                ],
            },
        },
    )

    assert response.status_code == 200
    assistant = response.json()["assistant"]
    assert "\ub80c\uc988\ub97c \uc120\ud0dd\ud588\uc2b5\ub2c8\ub2e4" not in assistant["text"]
    assert "node_a" not in assistant["text"]
    assert "node_b" not in assistant["text"]
    assert assistant["text"].startswith("1\ubc88 \uc544\uc774\ub514\uc5b4")
    assert assistant["node_candidates"][0]["content"] == (
        "What if 1\ubc88 \uc544\uc774\ub514\uc5b4 and "
        "3\ubc88 \uc544\uc774\ub514\uc5b4 swap order?"
    )
    assert assistant["node_candidates"][0]["rationale"] == (
        "Challenges the sequence assumption in 1\ubc88 \uc544\uc774\ub514\uc5b4."
    )
    relation = assistant["node_candidates"][0]["suggestedRelations"][0]
    assert relation["targetNodeId"] == "node_a"
