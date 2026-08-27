# 배포 가이드 (Vercel)

프론트엔드와 백엔드를 **각각 별도의 Vercel 프로젝트**로 배포한다. 같은 GitHub
레포의 서로 다른 디렉터리(`frontend/`, `backend/`)를 Root Directory로 지정하면 된다.

유저 테스트 로그는 **서버에 저장하지 않는다.** 프론트엔드가 세션 전체 로그를
들고 있다가, 세션 종료 시 JSON 파일로 자동 다운로드한다(요약 화면에 재다운로드
버튼도 있음). 덕분에 백엔드는 상태 없이(stateless) 서버리스로 돌아간다.

---

## 1. 백엔드 (FastAPI → Vercel Python)

관련 파일:
- `backend/api/index.py` — Vercel 서버리스 진입점(ASGI `app` 노출)
- `backend/vercel.json` — 모든 요청을 진입점으로 라우팅
- `backend/requirements.txt` — 런타임 의존성

### Vercel 프로젝트 설정
- **Root Directory**: `backend`
- **Framework Preset**: Other

### 환경 변수
| 키 | 값 | 설명 |
|----|----|------|
| `OPENAI_API_KEY` | `sk-...` | 실제 LLM 사용 시 (없으면 mock 동작) |
| `OPENAI_MODEL` | `gpt-4.1-mini` | (선택) 모델 변경 시 |
| `PERSIST_SESSION_LOGS` | `0` | **필수.** 서버리스는 디스크 저장 불가 — 끈다 |
| `FRONTEND_ORIGINS` | `https://<프론트도메인>.vercel.app` | CORS 허용 origin (쉼표로 여러 개) |

> `PERSIST_SESSION_LOGS=0`이면 백엔드는 파일을 쓰지 않고, 세션 존재 검증도
> 건너뛴다(인스턴스가 매번 달라지는 서버리스 환경에서 안전).

배포 후 `https://<백엔드도메인>/health` 가 `{"status":"ok"}` 면 정상.

---

## 2. 프론트엔드 (Vite + React → Vercel)

### Vercel 프로젝트 설정
- **Root Directory**: `frontend`
- **Framework Preset**: Vite (자동 감지: build `vite build`, output `dist`)

### 환경 변수 (빌드 타임)
| 키 | 값 |
|----|----|
| `VITE_API_BASE_URL` | `https://<백엔드도메인>` (끝에 `/` 없이) |

> Vite 환경 변수는 **빌드 시점**에 박힌다. 백엔드 URL을 바꾸면 프론트를 다시
> 배포해야 한다.

---

## 3. 배포 순서

1. 백엔드 먼저 배포 → 백엔드 도메인 확보
2. 프론트 `VITE_API_BASE_URL`에 백엔드 도메인 넣고 배포 → 프론트 도메인 확보
3. 백엔드 `FRONTEND_ORIGINS`에 프론트 도메인 넣고 재배포 (CORS)

---

## 4. 로그 수집 방식 (유저 테스트)

- 참가자가 세션을 끝내면(`Finish`) `ideation-log_<session>_<timestamp>.json`
  파일이 자동으로 다운로드된다.
- 다운로드가 막혔거나 놓친 경우, 종료 요약 화면의 **"세션 로그 다운로드"**
  버튼으로 다시 받을 수 있다.
- 파일에는 세션 메타데이터 + 캔버스 그래프 + 채팅 기록 + 전체 이벤트 로그
  (`session_started`, `node_created`, `user_message_sent`,
  `assistant_response_received`, `auto_action_triggered`, `mode_switch_*`,
  `session_finished` 등)가 들어 있다.

> ⚠️ 무인(원격) 테스트라면 참가자가 파일을 안 보내줄 위험이 있다. 모더레이터가
> 함께하는 테스트를 권장하며, 무인이라면 종료 시 로그를 별도 저장소(예:
> Vercel Blob/KV)로도 전송하는 백업 경로를 추가하는 것을 고려.
