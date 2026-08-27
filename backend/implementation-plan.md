# Backend Implementation Plan

이 문서는 `backend/`의 앞으로의 구현 순서를 체크리스트로 정리한다.

기준 문서는 `shared/api-contract.md`와 `shared/backend-design-proposal.md`이다. 현재 방향은 local-first FastAPI prototype이며, DB 없이 JSONL 세션 로그를 사용한다.

## Current State

- [x] FastAPI app 기본 구조가 있다.
- [x] `POST /api/sessions`로 세션을 생성하고 `session_started` 이벤트를 기록한다.
- [x] 채팅, 자동 액션, 모드 전환, 종료, 이벤트 기록/조회용 route와 Pydantic schema가 있다.
- [x] 세션 로그는 `data/sessions/{session_id}.jsonl`에 append-only로 저장된다.
- [x] `POST /api/sessions/{session_id}/mode-switch-reflection`는 mock reflective question을 반환한다.
- [x] 자동 액션은 요청된 `function` 값을 받아 mock 응답을 반환한다.
- [x] `graph.py`의 그래프 검증/요약 함수는 채팅에 필요한 최소 범위로 구현됐다.
- [x] `prompt_loader.py`의 prompt 로딩/rendering은 `backend/app/prompts/` 기준으로 구현됐다.
- [x] 일반 채팅은 LLM prompt 흐름으로 연결됐다.
- [ ] 자동 액션과 종료 요약은 아직 mock 흐름이다.
- [ ] 기능별 service module 구조는 아직 분리되지 않았다.

## Implementation Principles

- [ ] 백엔드는 자동 호출 조건을 직접 계산하지 않는다.
- [ ] 백엔드는 어떤 자동 기능을 실행할지 직접 선택하지 않는다.
- [ ] 프론트엔드가 보낸 `function`, `trigger`, `graph`, `score_snapshot`을 검증하고 실행한다.
- [ ] LLM 응답은 항상 `assistant.text + assistant.node_candidates` 형태로 정규화한다.
- [ ] LLM 후보 노드는 바로 캔버스에 저장하지 않고, 사용자가 선택할 수 있는 후보로만 반환한다.
- [ ] 점수 공식과 score taxonomy는 확정 전까지 확장 가능한 구조로 유지한다.
- [ ] user testing 분석을 위해 주요 이벤트는 누락 없이 JSONL 로그에 남긴다.

## Phase 1. Contract And Data Shape

- [x] `shared/api-contract.md`와 `backend/app/api/schemas.py`의 필드 이름을 다시 대조한다.
- [x] camelCase alias가 필요한 필드가 모두 Pydantic schema에 반영됐는지 확인한다.
- [x] `AssistantPayload.node_candidates`의 응답 필드 이름을 프론트엔드 기대값과 맞춘다.
- [x] `IdeationFunction`에서 `mode_switch_reflection`을 auto-action으로 받을지, 별도 endpoint만 사용할지 정리한다.
- [x] error response 형식을 실제 FastAPI exception handler에 연결할지 결정한다.
- [x] 별도 sample payload 파일은 두지 않고 `shared/api-contract.md`의 endpoint별 예시를 기준으로 삼는다.

## Phase 2. Graph Validation And Context

- [x] `backend/app/services/graph.py`의 `validate_graph`를 구현한다.
- [x] node id 중복을 검증한다.
- [x] edge id 중복을 검증한다.
- [x] edge의 `source`, `target`이 실제 node id를 참조하는지 검증한다.
- [x] self-loop을 허용할지 금지할지 결정하고 검증에 반영한다.
- [x] graph size 제한을 정한다.
  - [x] 최대 node 수
  - [x] 최대 edge 수
  - [x] node content 최대 길이
  - [x] LLM context에 포함할 최대 graph text 길이
- [x] `extract_attached_nodes`를 구현한다.
- [x] `summarize_graph`를 구현한다.
- [x] `build_compact_graph_context`를 구현한다.
- [x] graph validation 실패 시 400 응답과 명확한 error code를 반환한다.

## Phase 3. Prompt Loading

- [x] prompt 파일의 실제 위치를 확정한다.
  - [x] `backend/app/prompts/` 유지
  - [x] `shared/prompts/`로 이동하지 않는다.
- [x] `backend/app/services/prompt_loader.py`의 `PROMPT_ROOT`를 실제 위치와 맞춘다.
- [x] `load_prompt(prompt_name)`을 구현한다.
- [x] 없는 prompt 이름에 대해 명확한 예외를 반환한다.
- [x] `render_prompt(prompt_name, context)`를 구현한다.
- [ ] prompt 변수 누락을 테스트로 잡는다.
- [x] 각 prompt에 version 또는 filename 기반 debug 정보를 남긴다.

## Phase 4. LLM Adapter And Response Normalization

- [x] `llm.py`를 일반 LLM 호출 wrapper로 확장한다.
- [x] OpenAI API key가 없을 때 mock fallback을 유지한다.
- [x] chat text 응답용 호출과 JSON node candidate 응답용 호출을 분리한다.
- [ ] LLM JSON 응답 parsing 함수를 만든다.
- [ ] malformed JSON일 때 fallback 응답을 반환한다.
- [ ] node candidate가 schema를 통과하지 못하면 invalid candidate만 제거할지 전체 fallback할지 결정한다.
- [x] 모든 LLM 응답에 `DebugInfo.prompt_version`과 최소 metadata를 포함한다.

## Phase 5. Chat Message Flow

- [x] `sessions.send_message`에서 mock 문장 대신 LLM prompt를 호출한다.
- [x] message가 비어 있고 attached nodes만 있는 요청을 지원한다.
- [x] attached nodes와 compact graph context를 prompt에 포함한다.
- [x] chat history를 너무 길게 보내지 않도록 trimming 정책을 만든다.
- [ ] 응답의 node candidates를 `LlmNodeCandidate` schema로 정규화한다.
- [x] `user_message_sent`와 `assistant_response_received` 로그 payload가 분석에 충분한지 점검한다.
- [ ] chat endpoint 성공/실패 케이스 테스트를 추가한다.

## Phase 6. Automatic Function Flow

- [ ] 기능별 module 디렉터리를 만든다.
  - [ ] `backend/app/services/functions/scamper.py`
  - [ ] `backend/app/services/functions/clustering.py`
  - [ ] `backend/app/services/functions/blind_spot_check.py`
  - [ ] `backend/app/services/functions/challenger.py`
  - [ ] `backend/app/services/functions/mode_switch_reflection.py`
  - [ ] `backend/app/services/functions/finish_summary.py`
- [ ] `function_dispatcher.py`에서 기능별 module로 dispatch한다.
- [ ] 서버가 score 조건을 재계산하지 않는다는 boundary를 코드 구조로도 분명히 한다.
- [ ] 각 기능이 동일한 response schema를 반환하도록 공통 normalization helper를 만든다.
- [ ] SCAMPER prompt를 실제 LLM 호출에 연결한다.
- [ ] clustering prompt를 실제 LLM 호출에 연결한다.
- [ ] blind spot check prompt를 실제 LLM 호출에 연결한다.
- [ ] challenger prompt를 실제 LLM 호출에 연결한다.
- [ ] 자동 액션별 로그에 `trigger.condition`, `trigger.reason`, `score_snapshot`, `related_node_ids`가 남는지 확인한다.
- [ ] 자동 액션 endpoint 테스트를 기능별로 추가한다.

## Phase 7. Mode Switch And Finish Summary

- [ ] `mode-switch-reflection`을 별도 기능 module로 옮긴다.
- [ ] 전환 여부 판단은 프론트엔드 책임이라는 점을 prompt와 code path에 반영한다.
- [ ] reflective question이 사용자의 확인/거절을 유도하는 형태인지 검토한다.
- [ ] `finish_session`에서 mock summary 대신 LLM 기반 요약을 생성한다.
- [ ] final summary에 ideation flow, key nodes, open questions, next steps가 안정적으로 채워지게 한다.
- [ ] 종료 이벤트가 한 번만 기록되도록 idempotency 필요 여부를 검토한다.

## Phase 8. Session Logging And Export

- [ ] JSONL event schema를 문서화한다.
- [ ] event type 목록을 상수로 분리할지 결정한다.
- [ ] frontend-origin event와 backend-origin event를 구분하는 필드를 추가할지 검토한다.
- [ ] `GET /api/sessions/{session_id}/events`가 분석에 필요한 순서와 payload를 보존하는지 확인한다.
- [ ] session log가 너무 커질 때의 read/export 정책을 정한다.
- [ ] user testing용 export helper가 필요한지 결정한다.

## Phase 9. Tests And Local Verification

- [ ] `pytest`로 health check와 session logging 테스트를 유지한다.
- [ ] graph validation unit test를 추가한다.
- [ ] prompt loader unit test를 추가한다.
- [ ] LLM JSON parsing unit test를 추가한다.
- [ ] chat endpoint integration test를 추가한다.
- [ ] auto action endpoint integration test를 추가한다.
- [ ] mode switch reflection endpoint test를 확장한다.
- [ ] finish session endpoint test를 추가한다.
- [ ] OpenAI key 없이 mock fallback으로 전체 flow가 동작하는지 확인한다.
- [ ] OpenAI key가 있을 때 실제 LLM path가 최소 1회 smoke test 되는지 확인한다.

## Phase 10. Frontend Integration Readiness

- [ ] 프론트엔드에서 호출할 endpoint 목록을 최종 확인한다.
- [ ] request/response sample을 프론트엔드 코드와 맞춘다.
- [ ] CORS 설정이 local frontend origin과 맞는지 확인한다.
- [ ] baseline condition에서 자동 기능 UI가 호출되지 않아도 backend가 정상 동작하는지 확인한다.
- [ ] experimental condition에서 auto-action과 mode-switch-reflection 호출이 누락 없이 로그에 남는지 확인한다.
- [ ] 프론트엔드가 node candidate를 캔버스 노드로 변환할 때 필요한 필드가 응답에 충분한지 확인한다.

## Deferred Until Product Decision

- [ ] DB 도입 여부
- [ ] auth 또는 participant identity 강화
- [ ] 서버 authoritative graph state 관리
- [ ] 서버 측 score calculation
- [ ] 서버 측 automatic trigger detection
- [ ] streaming response
- [ ] multi-session dashboard
- [ ] user testing analytics UI

## Resolved Decisions

- [x] `mode_switch_reflection`은 `AutoActionRequest.function`에서 제외하고 별도 endpoint만 사용한다.

## Open Questions

- [ ] `NodeScore.custom`에 들어갈 key naming convention을 정해야 한다.
- [ ] LLM node candidate의 relation suggestion이 여러 기존 node를 참조할 때 UX가 감당 가능한지 확인해야 한다.
- [ ] prompt 파일 위치를 `backend/app/prompts`로 둘지 `shared/prompts`로 둘지 확정해야 한다.
- [ ] user testing 분석에 필요한 최소 event payload를 먼저 정해야 한다.

## Definition Of Done

- [ ] 모든 backend endpoint가 mock fallback 또는 실제 LLM path 중 하나로 안정적으로 응답한다.
- [ ] invalid graph, missing session, malformed LLM response에 대한 실패 처리가 명확하다.
- [ ] 세션 시작부터 종료까지 JSONL 로그로 재구성할 수 있다.
- [ ] 프론트엔드가 추가 변환 없이 request/response contract를 사용할 수 있다.
- [ ] `pytest`가 통과한다.
- [ ] OpenAI API key 없이도 local demo가 가능하다.
