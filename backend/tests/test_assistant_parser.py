from app.services.assistant_parser import parse_assistant_payload


def test_parse_assistant_payload_reads_json_candidates() -> None:
    raw_text = """
    {
      "text": "이 방향을 더 넓혀볼 수 있어요.",
      "node_candidates": [
        {
          "clientTempId": "candidate_1",
          "type": "question",
          "content": "다른 사용자에게도 작동할까?",
          "suggestedRelations": [
            {
              "targetNodeId": "node_1",
              "relation": "expands"
            }
          ],
          "rationale": "사용자 관점을 넓힙니다."
        }
      ]
    }
    """

    payload, metadata = parse_assistant_payload(raw_text)

    assert payload.text == "이 방향을 더 넓혀볼 수 있어요."
    assert len(payload.node_candidates) == 1
    # clientTempId is always reassigned to a session-unique id.
    assert payload.node_candidates[0].client_temp_id.startswith("cand_")
    assert payload.node_candidates[0].suggested_relations[0].target_node_id == "node_1"
    assert metadata["assistant_parse_status"] == "json"
    assert metadata["node_candidate_count"] == 1


def test_parse_assistant_payload_assigns_unique_candidate_ids() -> None:
    raw_text = """
    {
      "text": "두 가지 질문을 제안해요.",
      "node_candidates": [
        {"clientTempId": "candidate_1", "type": "question", "content": "질문 A"},
        {"clientTempId": "candidate_1", "type": "question", "content": "질문 B"}
      ]
    }
    """

    payload, _ = parse_assistant_payload(raw_text)

    ids = [candidate.client_temp_id for candidate in payload.node_candidates]
    assert len(ids) == 2
    assert all(id_.startswith("cand_") for id_ in ids)
    assert ids[0] != ids[1]  # even though the model reused "candidate_1"


def test_parse_assistant_payload_falls_back_to_text() -> None:
    payload, metadata = parse_assistant_payload("그냥 짧은 채팅 응답입니다.")

    assert payload.text == "그냥 짧은 채팅 응답입니다."
    assert payload.node_candidates == []
    assert metadata["assistant_parse_status"] == "fallback_text"


def test_parse_assistant_payload_normalizes_common_aliases() -> None:
    raw_text = """
    ```json
    {
      "assistant": {
        "message": "후보 하나를 캔버스에 올려볼 수 있어요.",
        "nodeCandidates": [
          {
            "type": "idea",
            "content": "관람 후 감상 릴레이"
          },
          {
            "type": "question",
            "content": "이 방향에서 사용자가 직접 더 보태야 할 경험은 무엇인가요?"
          }
        ]
      }
    }
    ```
    """

    payload, metadata = parse_assistant_payload(raw_text)

    assert payload.text == "후보 하나를 캔버스에 올려볼 수 있어요."
    assert len(payload.node_candidates) == 1
    assert payload.node_candidates[0].client_temp_id.startswith("cand_")
    assert payload.node_candidates[0].type == "question"
    assert payload.node_candidates[0].suggested_relations == []
    assert metadata["assistant_parse_status"] == "json"
