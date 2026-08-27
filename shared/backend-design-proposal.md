# Backend Design Proposal

## Scope

이 문서는 React Flow 캔버스와 채팅창으로 구성된 ideation prototype의 백엔드 설계 방향을 정리한다.

자세한 API request/response 명세는 [`api-contract.md`](./api-contract.md)를 기준으로 한다.

## Product Assumptions

- 화면은 좌측 채팅창과 우측 React Flow 캔버스로 나뉜다.
- 사용자가 LLM과 직접 상호작용할 수 있는 통로는 채팅창뿐이다.
- 캔버스에서는 노드 추가, 수정, 삭제, 연결이 가능하다.
- LLM 응답은 일반 텍스트와 노드 후보 리스트로 구성된다.
- 노드 후보는 채팅창 안에서 카드로 표시되고, 사용자가 선택해야 캔버스에 추가된다.
- 캔버스 자동 기능 호출은 사용자가 직접 선택하는 기능이 아니다.

## Architecture Decision

점수 계산과 조건 판단은 **프론트엔드가 담당한다.**

프론트엔드는 캔버스 interaction을 관찰하면서 점수를 계산하고, 조건 달성 여부를 판단하고, 실행할 기능까지 결정한다. 조건이 달성되었을 때만 현재 캔버스 상태, 점수 snapshot, 달성 조건, 실행할 기능을 서버로 보낸다.

모드 전환 제안도 같은 책임 분리를 따른다. 프론트엔드가 divergence quality, perspective coverage, fixation risk 같은 점수를 보고 전환 제안을 띄울 타이밍과 목표 모드를 결정한다. 백엔드는 `POST /api/sessions/{session_id}/mode-switch-reflection`에서 그 판단을 사용자에게 보여줄 reflective question 문장으로 바꾸는 역할만 맡는다.

서버는 해당 기능을 다시 선택하지 않는다. 서버는 요청을 검증하고, 요청된 기능에 해당하는 LLM prompt를 실행하고, 채팅창에 표시할 응답을 반환한다.

```txt
Frontend
  - canvas interaction tracking
  - score calculation
  - trigger condition detection
  - function selection
  - sends graph + score snapshot + trigger + function only when needed

Backend
  - request validation
  - graph validation
  - function dispatch
  - prompt construction
  - LLM call
  - response normalization
  - session event logging
```

이 구조를 선택하는 이유는 현재 프로젝트가 local-first prototype이고, React Flow 캔버스 상태와 interaction 맥락은 프론트엔드가 가장 정확하게 알고 있기 때문이다. 서버가 모든 캔버스 변경을 실시간으로 받아 authoritative state를 관리하는 방식은 저장, 동기화, 중복 호출, debounce 정책이 먼저 복잡해질 수 있다.

## Backend Responsibilities

백엔드는 다음 역할을 담당한다.

1. 세션 id를 생성한다.
2. 클라이언트가 보낸 graph를 검증한다.
3. 채팅 입력과 첨부 노드를 LLM context로 변환한다.
4. 자동 호출 요청의 `function` 값을 검증하고 해당 기능으로 dispatch한다.
5. 기능별 prompt를 구성하고 LLM을 호출한다.
6. LLM 응답을 `assistant.text + assistant.node_candidates` 형식으로 정규화한다.
7. 마무리 요청 시 graph와 chat history를 기반으로 최종 요약을 생성한다.
8. 유저 테스트 분석을 위해 세션 전체 이벤트를 JSONL 로그로 저장한다.

백엔드는 다음 역할을 하지 않는다.

- 캔버스 interaction마다 상태를 저장하지 않는다.
- 자동 호출 조건을 직접 계산하지 않는다.
- 자동 호출에서 어떤 기능을 실행할지 선택하지 않는다.
- 모드 전환이 필요한지 직접 판단하지 않는다.
- LLM 노드 후보를 캔버스에 직접 추가하지 않는다.
- React Flow 좌표, drag/drop, selection UI를 관리하지 않는다.

## Frontend Responsibilities

프론트엔드는 다음 역할을 담당한다.

1. React Flow graph state를 관리한다.
2. 캔버스 interaction 기반 점수를 계산한다.
3. 조건 달성 여부를 판단한다.
4. 조건에 맞는 기능을 선택한다.
5. 조건 달성 시 `POST /api/sessions/{session_id}/auto-actions`를 호출한다.
6. 전환 제안 조건 달성 시 `POST /api/sessions/{session_id}/mode-switch-reflection`를 호출한다.
7. 노드 추가, 수정, 삭제 등 캔버스 이벤트를 `POST /api/sessions/{session_id}/events`로 기록한다.
8. LLM 노드 후보 카드를 캔버스 노드로 변환해 추가한다.

## Main Data Flow

### Chat Flow

```txt
User
  -> types text and/or attaches canvas nodes
  -> frontend sends message + attached_nodes + current graph
  -> backend builds a mode-aware chat prompt
  -> backend returns assistant text + node candidates
  -> frontend displays text and candidate cards
  -> user chooses which cards to add to the canvas
```

채팅 요청은 일반적인 LLM 상호작용이다. 채팅 요청 자체가 캔버스를 직접 수정하지 않는다.

### Automatic Canvas Flow

```txt
User
  -> edits canvas
  -> frontend recalculates score
  -> frontend detects trigger condition
  -> frontend selects function
  -> frontend sends graph + score_snapshot + trigger + function
  -> backend executes the requested function
  -> backend returns assistant text + node candidates
  -> frontend displays result in the chat panel
```

자동 호출의 핵심은 `function`이 서버에서 추론되는 값이 아니라 프론트에서 결정되어 요청에 포함되는 값이라는 점이다.

### Mode Switch Reflection Flow

```txt
User
  -> edits canvas or chats
  -> frontend recalculates divergence/convergence scores
  -> frontend decides that a mode switch prompt should be shown
  -> frontend sends current mode + suggested mode + trigger + graph
  -> backend generates a reflective question
  -> frontend asks the user to confirm or ignore the mode switch
```

전환은 사용자의 명시적 선택으로만 발생한다. 백엔드는 전환 질문을 생성하지만 mode state를 직접 바꾸지 않는다.

### Session Logging Flow

```txt
Backend
  -> writes session_started when a session is created
  -> writes user_message_sent and assistant_response_received for chat
  -> writes auto_action_triggered and assistant_response_received for auto actions
  -> writes mode_switch_reflection_requested and mode_switch_suggested for mode prompts
  -> writes session_finished when the session ends

Frontend
  -> writes node_created / node_updated / node_deleted
  -> writes edge_created / edge_deleted
  -> writes node_candidate_accepted / node_candidate_dismissed
```

로그는 DB 없이 `data/sessions/{session_id}.jsonl`에 append-only로 저장한다. 한 줄이 하나의 이벤트이며, user testing 이후 `GET /api/sessions/{session_id}/events`로 전체 세션 흐름을 확인할 수 있다.

## LLM Functions

자동 호출에서 사용할 기능은 다음 네 가지를 우선 지원한다.

```txt
scamper
clustering
blind_spot_check
challenger
mode_switch_reflection
```

각 기능은 별도 prompt module을 가진다. 기능별 출력은 모두 같은 응답 스키마를 사용한다.

```json
{
  "assistant": {
    "text": "string",
    "node_candidates": []
  },
  "used_function": "scamper"
}
```

## Prompt Modules

```txt
shared/prompts/
  ideation_system.md
  chat_general.md
  scamper.md
  clustering.md
  blind_spot_check.md
  challenger.md
  mode_switch_reflection.md
  finish_summary.md
```

SCAMPER, clustering, blind spot check, challenger, mode switch reflection은 prompt 품질이 결과 품질을 크게 좌우하므로 `api-contract.md`의 endpoint별 request/response 예시와 backend endpoint test를 기준으로 반복 검증한다.

## Service Layout Proposal

```txt
backend/app/
  api/
    routes.py
    schemas.py

  services/
    sessions.py
    graph.py
    llm.py
    event_logger.py
    prompt_loader.py
    function_dispatcher.py
    functions/
      scamper.py
      clustering.py
      blind_spot_check.py
      challenger.py
      mode_switch_reflection.py
      finish_summary.py
```

### sessions.py

- session id 생성
- chat history normalization
- session lifecycle event 기록
- mode switch reflection 요청 처리

### event_logger.py

- `data/sessions/{session_id}.jsonl` 파일 생성
- session event append
- session event read/export
- timestamp와 payload JSON serialization

### graph.py

- graph schema validation
- attached node extraction
- graph summary 생성
- LLM context에 넣을 compact graph text 생성

### function_dispatcher.py

- 요청된 `function` 값 검증
- 기능별 service로 dispatch
- 서버가 점수 조건을 보고 기능을 고르지는 않음
- auto-action event 기록

### llm.py

- OpenAI client wrapper
- mock fallback
- JSON response parsing
- malformed response fallback

### functions/\*

- 기능별 prompt input 구성
- 기능별 response normalization
- 기능별 endpoint test와 prompt fixture 관리

## Error Handling

초기 버전에서 필요한 주요 에러 코드는 다음과 같다.

- `INVALID_GRAPH`
- `INVALID_ATTACHED_NODE`
- `INVALID_FUNCTION`
- `INVALID_TRIGGER`
- `LLM_RESPONSE_PARSE_FAILED`
- `SESSION_NOT_FOUND`

## Implementation Phases

### Phase 1: Session API

- `POST /api/sessions`
- session id 생성
- 초기 graph schema 검증

### Phase 2: Shared Schema and Chat API

- `CanvasGraph`, `CanvasNode`, `CanvasEdge`, `AttachedNode`, `LlmNodeCandidate` schema 정의
- `POST /api/sessions/{session_id}/messages`
- mock LLM response로 `text + node_candidates` 반환

### Phase 3: Automatic Function API

- `POST /api/sessions/{session_id}/auto-actions`
- `function` 필수 입력으로 받기
- 서버는 function 선택 없이 dispatch만 수행

### Phase 4: Mode Switch Reflection and Session Logging

- `POST /api/sessions/{session_id}/mode-switch-reflection`
- `POST /api/sessions/{session_id}/events`
- `GET /api/sessions/{session_id}/events`
- `data/sessions/{session_id}.jsonl` 기반 전체 이벤트 로그 저장

### Phase 5: Prompt Iteration

- SCAMPER prompt
- clustering prompt
- blind spot check prompt
- challenger prompt
- mode switch reflection prompt
- API 명세 예시와 endpoint test 기반 반복 테스트

### Phase 6: Finish Summary

- `POST /api/sessions/{session_id}/finish`
- graph + chat history 기반 흐름 요약
- 주요 노드, 열린 질문, 다음 단계 정리
