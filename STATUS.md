# 구현 현황 및 남은 작업

> 기준일: 2026-05-24

---

## 프로젝트 개요

AI 스캐폴딩 기반 아이디에이션 도구. 캔버스(React Flow) + 채팅(LLM) 구조로, Diverge / Converge 두 모드에서 SCAMPER, Clustering, Blind Spot Check, Challenger 등의 AI 개입을 제공한다. 사용자 연구(Experimental vs. Baseline 조건 비교)를 위한 프로토타입.

---

## 완료된 구현

### 백엔드

| 영역 | 상태 | 비고 |
|------|------|------|
| FastAPI 앱 기본 구조 | ✅ | `backend/app/main.py` |
| API 스키마 전체 정의 | ✅ | `schemas.py` — CanvasNode, CanvasEdge, LlmNodeCandidate 등 |
| `POST /sessions` 세션 생성 | ✅ | 세션 ID 발급, `session_started` 이벤트 기록 |
| `POST /sessions/{id}/messages` 채팅 | ✅ | LLM 호출 연결, mock fallback 지원 |
| `POST /sessions/{id}/auto-actions` | ✅ (mock) | dispatcher는 있지만 실제 LLM 미연결 |
| `POST /sessions/{id}/mode-switch-reflection` | ✅ (mock) | 하드코딩된 텍스트 반환 |
| `POST /sessions/{id}/finish` | ✅ (mock) | LLM 미연결, 단순 통계 요약 반환 |
| `POST /sessions/{id}/events` | ✅ | 클라이언트 이벤트 JSONL 기록 |
| `GET /sessions/{id}/events` | ✅ | 이벤트 목록 조회 |
| JSONL 세션 로그 (`data/sessions/`) | ✅ | append-only, DB 없이 파일 기반 |
| 그래프 검증 (`graph.py`) | ✅ | 중복 ID, 참조 무결성, self-loop, 크기 제한 |
| 그래프 컨텍스트 빌드 | ✅ | `build_compact_graph_context`, `summarize_graph` |
| 프롬프트 로더 | ✅ | `backend/app/prompts/` 기반, 버전 정보 포함 |
| LLM 어댑터 (`llm.py`) | ✅ | OpenAI 호출, API key 없을 때 mock fallback |
| LLM 응답 파싱 (`assistant_parser.py`) | ✅ | JSON 추출, alias 정규화, fallback text |
| 프롬프트 초안 파일 | ✅ | `chat_general.md`, `scamper/`, `clustering.md`, `challenger.md`, `blind_spot_check.md` |
| CORS 설정 | ✅ | 로컬 프론트엔드 origin 허용 |

### 프론트엔드

| 영역 | 상태 | 비고 |
|------|------|------|
| React + Vite + TypeScript 기본 구조 | ✅ | |
| WorkspaceContext (전역 상태) | ✅ | 세션, 모드, 노드/엣지, 채팅 메시지 통합 관리 |
| ReactFlow 캔버스 (`IdeationCanvas`) | ✅ | 노드 추가·이동·연결·삭제, 더블클릭 노드 생성 |
| IdeaNode (idea/question/assumption/constraint) | ✅ | 타입별 스타일, Edit/Attach 버튼 |
| ClusterNode | ✅ | 별도 노드 타입 |
| 노드 인라인 편집 | ✅ | 텍스트 수정, Save/Cancel |
| 노드 채팅 첨부 (Attach) | ✅ | 채팅 전송 시 attached node 포함 |
| 채팅 패널 (`ChatPanel`, `ChatInput`, `ChatMessage`) | ✅ | 메시지 목록, 로딩 인디케이터, 입력창 |
| 노드 후보 카드 (`NodeCandidateCard`) | ✅ | LLM 제안 노드 수락/거절 |
| 헤더 (모드 토글, 타이머, Finish 버튼) | ✅ | |
| Auto-trigger 감지 및 API 호출 | ✅ | 점수 계산, 45초 쿨다운, SCAMPER/clustering/challenger 트리거 |
| Mode-switch reflection 트리거 | ✅ | divergence_quality > 0.75, 노드 5개 이상일 때 |
| 세션 종료 및 요약 모달 (`SessionSummary`) | ✅ | |
| 이벤트 로깅 (node 생성·수정·후보 수락·거절) | ✅ | |

---

## 남은 구현 사항

### 우선순위 높음 — 사용자 연구 전 필수

#### 백엔드: Auto-action LLM 실제 연결

현재 `dispatch_auto_action`은 하드코딩된 텍스트를 반환한다. 각 기능 모듈을 실제 LLM 호출로 연결해야 한다.

- [ ] `functions/scamper.py` — SCAMPER 프롬프트 + LLM 호출 구현
- [ ] `functions/clustering.py` — clustering 프롬프트 + LLM 호출 구현
- [ ] `functions/blind_spot_check.py` — blind spot check 프롬프트 + LLM 호출 구현
- [ ] `functions/challenger.py` — challenger 프롬프트 + LLM 호출 구현
- [ ] `function_dispatcher.py`에서 각 모듈로 실제 dispatch 연결

#### 백엔드: 세션 종료 요약 LLM 연결

현재 `finish_session`은 노드 수·엣지 수만 반환한다.

- [ ] `functions/finish_summary.py` 구현 — LLM 기반 아이디에이션 흐름, key nodes, open questions, next steps 생성
- [ ] `sessions.finish_session`에서 `finish_summary` 모듈 호출

#### 백엔드: Mode-switch reflection LLM 연결

현재 하드코딩된 메시지 반환.

- [ ] `sessions.create_mode_switch_reflection`을 LLM 기반 reflective question으로 교체
- [ ] 전환 판단이 프론트엔드 책임임을 prompt에 명확히 반영

---

### 우선순위 중간 — 품질 및 안정성

#### 백엔드: LLM 응답 파싱 강화

- [ ] malformed JSON일 때 fallback 응답 정책 확정 및 처리
- [ ] node candidate가 schema 통과 실패 시 invalid만 제거할지 전체 fallback할지 결정

#### 백엔드: 테스트 보강

- [ ] graph validation unit test
- [ ] prompt loader unit test (변수 누락 케이스)
- [ ] LLM JSON parsing unit test
- [ ] chat endpoint integration test (성공/실패)
- [ ] auto-action endpoint integration test (기능별)
- [ ] finish session endpoint test

#### 프론트엔드: Baseline 조건 구성 ✅

- [x] 첫 화면(SetupScreen)에서 언어와 함께 세션 방식(experimental/baseline) 선택
- [x] baseline도 **동일한 워크스페이스(캔버스 + 채팅)** 사용. 단 scaffolding만 제외:
  - auto-action(SCAMPER/Clustering/Blind Spot/Challenger) 미발동
  - mode-switch reflection 미발동, 모드 토글·AI 기능 소개 패널 숨김
  - 채팅은 평문 응답만 (노드 후보 카드 없음)
- [x] 백엔드 통합: `POST /sessions/{id}/messages`가 `condition`으로 분기. baseline은
  `_send_baseline_turn` → `chat_baseline.md`(최소 system 프롬프트) + `llm.generate_plain_reply`
  (system + 멀티턴 + user 메시지, judge·노드후보 없음). 첨부 노드는 평문 컨텍스트로만 전달
- [x] baseline 세션도 JSONL 이벤트 로깅 + 종료 시 세션 요약/로그(실험군과 동일 경로)

---

### 우선순위 낮음 — 추후 개선 또는 연구 후 결정

#### 세션 로그 및 Export

- [ ] JSONL event schema 문서화
- [ ] frontend-origin / backend-origin 이벤트 구분 필드 추가 검토
- [ ] user testing용 export helper 필요 여부 결정

#### 미결 설계 결정

- [ ] `NodeScore.custom`에 들어갈 key naming convention 확정
- [ ] LLM node candidate의 relation suggestion이 여러 기존 노드를 참조할 때 UX 검토
- [ ] 사용자 연구 분석에 필요한 최소 event payload 목록 확정

#### 프론트엔드 UX 개선

- [ ] 노드 타입별 시각적 차별화 강화 (현재 색상만 다름)
- [ ] Auto-trigger 발동 시 사용자에게 시각적 피드백 추가
- [ ] Mode-switch 확인/거절 UI 명확화

---

## 보류 중 (제품 방향 결정 후)

- DB 도입
- auth / participant identity
- 서버 측 score 계산 및 auto-trigger 감지
- streaming response
- multi-session dashboard
- user testing analytics UI

---

## 현재 동작 범위

로컬 환경에서 `OPENAI_API_KEY` 없이도 mock fallback으로 전체 플로우가 동작한다.
- 세션 생성 → 채팅(LLM 또는 mock) → 노드 추가/편집 → 자동 트리거(mock 응답) → 세션 종료(mock 요약)

`OPENAI_API_KEY` 설정 시 채팅은 실제 LLM 경로로 동작하고, auto-action과 finish는 여전히 mock이다.
