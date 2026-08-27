# API Contract

이 문서는 backend API의 request/response 명세를 정리한다.

설계 방향과 책임 분리는 [`backend-design-proposal.md`](./backend-design-proposal.md)를 기준으로 한다.

## Common Types

### IdeationMode

```ts
type IdeationMode = "diverge" | "converge";
```

### AutoActionFunction

자동 호출에서 프론트엔드가 선택해 서버로 보내는 기능 이름이다.

```ts
type AutoActionFunction =
  | "scamper"
  | "clustering"
  | "blind_spot_check"
  | "challenger";
```

### IdeationFunction

백엔드가 실행하는 전체 LLM 기능 이름이다. `AutoActionFunction`에 모드 전환 질문 생성을 더한 상위 개념으로만 사용한다.

```ts
type IdeationFunction = AutoActionFunction | "mode_switch_reflection";
```

`mode_switch_reflection`은 `/auto-actions`의 `function` 값으로 보내지 않는다. 프론트엔드가 점수와 조건을 보고 전환 제안을 띄울 타이밍을 판단한 뒤, `POST /api/sessions/{session_id}/mode-switch-reflection`으로 현재 graph, score snapshot, suggested mode를 보내면 백엔드는 사용자에게 보여줄 reflective question 문장만 생성한다.

### CanvasGraph

```ts
type CanvasGraph = {
  nodes: CanvasNode[];
  edges: CanvasEdge[];
};
```

### CanvasNode

```ts
type CanvasNode = {
  id: string;
  type: "idea" | "question" | "assumption" | "constraint" | "cluster";
  content: string;
  position?: {
    x: number;
    y: number;
  };
  score?: NodeScore;
};
```

### CanvasEdge

```ts
type CanvasEdge = {
  id: string;
  source: string;
  target: string;
  relation:
    | "supports"
    | "conflicts"
    | "expands"
    | "answers"
    | "reframes"
    | "belongs_to";
  label?: string;
};
```

### NodeScore

점수 공식은 아직 미정이므로 확장 가능한 구조로 둔다.

```ts
type NodeScore = {
  novelty?: number;
  feasibility?: number;
  clarity?: number;
  risk?: number;
  connectedness?: number;
  custom?: Record<string, number>;
};
```

### AttachedNode

채팅창에 캔버스 노드를 첨부할 때 서버로 보내는 최소 구조다.

```ts
type AttachedNode = {
  id: string;
  content: string;
  type?: CanvasNode["type"];
  score?: NodeScore;
  connectedNodeIds?: string[];
};
```

### LlmNodeCandidate

LLM이 채팅 응답과 함께 반환하는 노드 후보 카드다. 이 단계에서는 아직 캔버스에 추가된 노드가 아니다.

```ts
type LlmNodeCandidate = {
  clientTempId: string;
  type: CanvasNode["type"];
  content: string;
  suggestedRelations?: SuggestedRelation[];
  rationale?: string;
};
```

### SuggestedRelation

```ts
type SuggestedRelation = {
  targetNodeId: string;
  relation: CanvasEdge["relation"];
  label?: string;
};
```

### AssistantPayload

```ts
type AssistantPayload = {
  text: string;
  node_candidates: LlmNodeCandidate[];
};
```

### SessionCondition

유저 테스트에서 실험 조건과 baseline 조건을 구분하기 위한 값이다.

```ts
type SessionCondition = "experimental" | "baseline";
```

## POST /api/sessions

Starts a local ideation session.

### Request

```json
{
  "mode": "diverge",
  "condition": "experimental",
  "participant_id": "p01",
  "initial_graph": {
    "nodes": [],
    "edges": []
  }
}
```

`mode` defaults to `diverge`. `condition` defaults to `experimental`. `initial_graph` defaults to an empty graph.

### Response

```json
{
  "session_id": "3a3e4f3a-30b2-4f4f-a586-99ddc7c9c79e",
  "mode": "diverge",
  "condition": "experimental",
  "participant_id": "p01",
  "created_at": "2026-05-21T12:00:00Z"
}
```

The backend writes a `session_started` event to the session JSONL log when this endpoint succeeds.

## POST /api/sessions/{session_id}/messages

Sends the user's direct chat input to the LLM.

The user may send text, attached nodes, or both. This endpoint returns chat text and optional node candidates, but it does not mutate the canvas directly.

### Request

```json
{
  "mode": "diverge",
  "message": "이 아이디어를 좀 더 다양하게 확장해줘",
  "attached_nodes": [
    {
      "id": "node_1",
      "content": "전시 관람 후 감상 공유: 학생들이 관람 후 짧은 감상을 남기고 서로 볼 수 있게 한다.",
      "type": "idea",
      "score": {
        "novelty": 0.4,
        "feasibility": 0.8
      }
    }
  ],
  "graph": {
    "nodes": [],
    "edges": []
  },
  "chat_history": [
    {
      "role": "user",
      "text": "첫 아이디어를 만들어줘"
    },
    {
      "role": "assistant",
      "text": "좋아요. 먼저 관람 전/중/후 경험으로 나눠볼게요."
    }
  ]
}
```

### Response

```json
{
  "message_id": "msg_456",
  "assistant": {
    "text": "좋아요. 첨부한 아이디어는 관람 이후의 사회적 확장에 가깝습니다. 아래 후보 중 하나를 캔버스에 추가해볼 수 있어요.",
    "node_candidates": [
      {
        "clientTempId": "candidate_1",
        "type": "idea",
        "content": "감상 릴레이 질문: 한 학생의 감상이 다음 학생에게 짧은 질문으로 이어지게 만든다.",
        "suggestedRelations": [
          {
            "targetNodeId": "node_1",
            "relation": "expands"
          }
        ],
        "rationale": "기존 감상 공유 아이디어를 상호작용 구조로 확장합니다."
      }
    ]
  },
  "debug": {
    "prompt_version": "chat_general_v1"
  }
}
```

## POST /api/sessions/{session_id}/auto-actions

Runs an internal LLM ideation function after the frontend detects a canvas scoring condition.

The frontend must send the selected `function`. The backend validates and executes that requested function; it does not choose the function from score conditions.

Supported functions:

- `scamper`
- `clustering`
- `blind_spot_check`
- `challenger`

Mode switch reflection uses `POST /api/sessions/{session_id}/mode-switch-reflection` instead of this endpoint.

### Request

```json
{
  "mode": "converge",
  "function": "clustering",
  "trigger": {
    "id": "trigger_789",
    "condition": "high_similarity_cluster_candidate",
    "reason": "Several nodes have high similarity and dense connections.",
    "score_snapshot": {
      "clusterability": 0.86,
      "graph_density": 0.72,
      "average_novelty": 0.31,
      "risk": 0.44
    },
    "related_node_ids": ["node_1", "node_2", "node_3"]
  },
  "graph": {
    "nodes": [],
    "edges": []
  }
}
```

### Response

```json
{
  "message_id": "msg_790",
  "assistant": {
    "text": "비슷한 아이디어들이 하나의 방향으로 묶일 수 있어요. 아래 클러스터 후보를 확인해보세요.",
    "node_candidates": [
      {
        "clientTempId": "candidate_cluster_1",
        "type": "cluster",
        "content": "관람 후 사회적 확장: 감상 공유, 릴레이 질문, 그룹 피드백을 묶는 방향입니다.",
        "suggestedRelations": [
          {
            "targetNodeId": "node_1",
            "relation": "belongs_to"
          },
          {
            "targetNodeId": "node_2",
            "relation": "belongs_to"
          }
        ]
      }
    ]
  },
  "used_function": "clustering",
  "trigger_handled": true,
  "debug": {
    "prompt_version": "clustering_v1"
  }
}
```

## POST /api/sessions/{session_id}/mode-switch-reflection

Generates a reflective mode-switch suggestion after the frontend decides that a mode transition prompt should be shown.

The frontend still owns score calculation, threshold detection, and the decision to ask for a transition. The backend only turns the current graph, score snapshot, and suggested target mode into a user-facing question.

### Request

```json
{
  "mode": "diverge",
  "suggested_mode": "converge",
  "trigger": {
    "id": "trigger_mode_001",
    "condition": "divergence_coverage_threshold_reached",
    "reason": "Ideas cover several perspectives and are ready for grouping.",
    "score_snapshot": {
      "divergence_quality": 0.82,
      "perspective_coverage": 0.76,
      "fixation_risk": 0.21
    },
    "related_node_ids": ["node_1", "node_2", "node_3"]
  },
  "graph": {
    "nodes": [],
    "edges": []
  },
  "chat_history": []
}
```

### Response

```json
{
  "message_id": "msg_901",
  "assistant": {
    "text": "지금까지 아이디어가 여러 방향으로 충분히 퍼진 것 같아요. 이제 비슷한 방향끼리 묶어보는 단계로 넘어가도 괜찮을까요?",
    "node_candidates": []
  },
  "suggested_mode": "converge",
  "requires_user_confirmation": true,
  "debug": {
    "prompt_version": "mode_switch_reflection_v1"
  }
}
```

The backend writes `mode_switch_reflection_requested` and `mode_switch_suggested` events to the session log.

## POST /api/sessions/{session_id}/finish

Finishes an ideation session and creates a final flow summary.

### Request

```json
{
  "graph": {
    "nodes": [],
    "edges": []
  },
  "chat_history": [],
  "session_duration_seconds": 900
}
```

### Response

```json
{
  "summary": {
    "title": "관람 후 감상 공유를 중심으로 한 학생 참여형 도슨트 경험",
    "flow": [
      "초기에는 전시 관람 경험 개선이라는 넓은 문제에서 출발했다.",
      "Diverge 단계에서 감상 공유, 릴레이 질문, 그룹 피드백 아이디어가 생성되었다.",
      "Converge 단계에서 관람 후 사회적 확장이라는 방향으로 묶였다."
    ],
    "key_nodes": ["node_1", "node_2", "node_3"],
    "open_questions": [
      "학생들이 감상을 남길 충분한 동기가 있는가?",
      "공유된 감상이 다음 관람자에게 방해가 되지 않는가?"
    ],
    "next_steps": [
      "감상 릴레이 질문 프로토타입을 하나 만든다.",
      "3명 단위의 짧은 사용 테스트를 진행한다."
    ]
  }
}
```

The backend writes a `session_finished` event to the session log.

## POST /api/sessions/{session_id}/events

Stores a user-testing event in the session JSONL log. This endpoint is for frontend-owned canvas events that do not naturally pass through chat or auto-action APIs, such as node creation, node edits, node deletion, edge changes, candidate acceptance, and candidate dismissal.

### Request

```json
{
  "event_type": "node_created",
  "timestamp": "2026-05-21T12:05:00Z",
  "mode": "diverge",
  "payload": {
    "node": {
      "id": "node_1",
      "type": "idea",
      "content": "감상 릴레이 질문"
    },
    "source": "user_canvas"
  }
}
```

### Response

```json
{
  "session_id": "3a3e4f3a-30b2-4f4f-a586-99ddc7c9c79e",
  "event_id": "evt_123",
  "event_type": "node_created",
  "logged_at": "2026-05-21T12:05:01Z"
}
```

Recommended event types:

```txt
session_started
user_message_sent
assistant_response_received
auto_action_triggered
mode_switch_reflection_requested
mode_switch_suggested
node_created
node_updated
node_deleted
edge_created
edge_deleted
node_candidate_accepted
node_candidate_dismissed
session_finished
```

## GET /api/sessions/{session_id}/events

Returns the full JSONL event list for local inspection or user-study export.

### Response

```json
{
  "session_id": "3a3e4f3a-30b2-4f4f-a586-99ddc7c9c79e",
  "event_count": 3,
  "events": []
}
```

## Error Response

```json
{
  "error": {
    "code": "INVALID_GRAPH",
    "message": "Edge source node does not exist.",
    "details": {
      "edge_id": "edge_1",
      "source": "missing_node"
    }
  }
}
```

Primary error codes:

- `INVALID_GRAPH`
- `INVALID_ATTACHED_NODE`
- `INVALID_FUNCTION`
- `INVALID_TRIGGER`
- `LLM_RESPONSE_PARSE_FAILED`
- `REQUEST_VALIDATION_FAILED`
- `SESSION_NOT_FOUND`
