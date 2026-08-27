export type IdeationMode = "diverge" | "converge";

export type SessionCondition = "experimental" | "baseline";
export type ResponseLanguage = "ko" | "en";

export type AutoActionFunction =
  | "scamper"
  | "clustering"
  | "blind_spot_check"
  | "challenger";

export type IdeationFunction =
  | AutoActionFunction
  | "mode_switch_reflection";

export type CanvasNodeType =
  | "idea"
  | "question"
  | "assumption"
  | "constraint"
  | "cluster";

export type LlmNodeCandidateType =
  | "question"
  | "assumption"
  | "constraint"
  | "cluster";

export type EdgeRelation =
  | "supports"
  | "conflicts"
  | "expands"
  | "answers"
  | "reframes"
  | "belongs_to";

export type NodeScore = {
  novelty?: number;
  feasibility?: number;
  clarity?: number;
  risk?: number;
  connectedness?: number;
  custom?: Record<string, number>;
};

export type CanvasNode = {
  id: string;
  type: CanvasNodeType;
  content: string;
  displayNumber?: number;
  position?: { x: number; y: number };
  score?: NodeScore;
};

export type CanvasEdge = {
  id: string;
  source: string;
  target: string;
  relation: EdgeRelation;
  label?: string;
};

export type CanvasGraph = {
  nodes: CanvasNode[];
  edges: CanvasEdge[];
};

export type AttachedNode = {
  id: string;
  content: string;
  type?: CanvasNodeType;
  score?: NodeScore;
  connectedNodeIds?: string[];
};

export type SuggestedRelation = {
  targetNodeId: string;
  relation: EdgeRelation;
  label?: string;
};

export type LlmNodeCandidate = {
  clientTempId: string;
  type: LlmNodeCandidateType;
  content: string;
  suggestedRelations?: SuggestedRelation[];
  rationale?: string;
};

export type AssistantPayload = {
  text: string;
  node_candidates: LlmNodeCandidate[];
};

export type ChatHistoryItem = {
  role: "user" | "assistant";
  text: string;
};

export type ScoreSnapshot = {
  graph_density?: number;
  average_novelty?: number;
  clusterability?: number;
  risk?: number;
  divergence_quality?: number;
  perspective_coverage?: number;
  fixation_risk?: number;
};

// ── Activity Metrics ──────────────────────────────────────

export type RecentEvent = {
  event_type:
    | "node_created"
    | "node_updated"
    | "node_deleted"
    | "node_candidate_accepted"
    | "node_candidate_dismissed"
    | "message_sent"
    | "auto_action_triggered";
  elapsed_seconds: number;
  // For auto_action_triggered: which function ran. Surfaced to the judge so it
  // can avoid repeating the same kind of intervention back-to-back.
  function?: string;
};

export type ActivityMetrics = {
  total_nodes: number;
  total_edges: number;
  elapsed_seconds: number;
  message_count: number;
  node_type_counts: Record<string, number>;
  recent_events: RecentEvent[];
};

// ── POST /api/sessions ────────────────────────────────────

export type CreateSessionRequest = {
  mode?: IdeationMode;
  condition?: SessionCondition;
  participant_id?: string;
  initial_graph?: CanvasGraph;
};

export type CreateSessionResponse = {
  session_id: string;
  mode: IdeationMode;
  condition: SessionCondition;
  participant_id: string | null;
  created_at: string;
};

// ── POST /api/sessions/{id}/messages ─────────────────────

export type SendMessageRequest = {
  mode: IdeationMode;
  message: string;
  responseLanguage?: ResponseLanguage;
  condition?: SessionCondition;
  attached_nodes: AttachedNode[];
  graph: CanvasGraph;
  chat_history: ChatHistoryItem[];
  activity_metrics: ActivityMetrics;
};

export type AutoActionSuggestion = {
  action: AutoActionFunction | "mode_switch" | null;
  suggested_mode?: IdeationMode | null;
  reason: string;
};

export type SendMessageResponse = {
  message_id: string;
  assistant: AssistantPayload;
  auto_action_suggestion?: AutoActionSuggestion;
  debug?: Record<string, unknown>;
};

// ── POST /api/sessions/{id}/auto-actions ─────────────────

export type AutoActionRequest = {
  mode: IdeationMode;
  function: AutoActionFunction;
  responseLanguage?: ResponseLanguage;
  trigger: {
    id: string;
    condition: string;
    reason: string;
    score_snapshot: ScoreSnapshot;
    related_node_ids: string[];
  };
  graph: CanvasGraph;
};

export type AutoActionResponse = {
  message_id: string;
  assistant: AssistantPayload;
  used_function: AutoActionFunction;
  trigger_handled: boolean;
  debug?: Record<string, unknown>;
};

// ── POST /api/sessions/{id}/mode-switch-reflection ───────

export type ModeSwitchReflectionRequest = {
  mode: IdeationMode;
  suggested_mode: IdeationMode;
  responseLanguage?: ResponseLanguage;
  trigger: {
    id: string;
    condition: string;
    reason: string;
    score_snapshot: ScoreSnapshot;
    related_node_ids: string[];
  };
  graph: CanvasGraph;
  chat_history: ChatHistoryItem[];
};

export type ModeSwitchReflectionResponse = {
  message_id: string;
  assistant: AssistantPayload;
  suggested_mode: IdeationMode;
  requires_user_confirmation: boolean;
  debug?: Record<string, unknown>;
};

// ── POST /api/sessions/{id}/finish ───────────────────────

export type FinishSessionRequest = {
  responseLanguage?: ResponseLanguage;
  graph: CanvasGraph;
  chat_history: ChatHistoryItem[];
  session_duration_seconds: number;
};

export type SessionSummaryData = {
  title: string;
  flow: string[];
  key_nodes: string[];
  open_questions: string[];
  next_steps: string[];
};

export type FinishSessionResponse = {
  summary: SessionSummaryData;
};

// ── POST /api/sessions/{id}/events ───────────────────────

export type SessionEventType =
  | "node_created"
  | "node_updated"
  | "node_deleted"
  | "edge_created"
  | "edge_deleted"
  | "node_candidate_accepted"
  | "node_candidate_dismissed";

export type LogEventRequest = {
  event_type: SessionEventType;
  timestamp: string;
  elapsed_seconds: number;
  mode: IdeationMode;
  payload: Record<string, unknown>;
};

export type LogEventResponse = {
  session_id: string;
  event_id: string;
  event_type: SessionEventType;
  logged_at: string;
};

// ── Error ─────────────────────────────────────────────────

export type ApiError = {
  error: {
    code: string;
    message: string;
    details?: Record<string, unknown>;
  };
};
