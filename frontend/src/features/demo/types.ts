import type {
  IdeationMode,
  LlmNodeCandidate,
  SessionSummaryData,
} from "../../types/api";

// ── Recorded user-test log (subset we replay) ─────────────

export type DemoLang = "ko" | "en";

export type DemoAttachedNode = {
  id: string;
  label: string;
  content: string;
  type: string;
};

export type DemoEvent = {
  event_id: string;
  event_type: string;
  timestamp: string;
  elapsed_seconds: number;
  mode: IdeationMode;
  payload: Record<string, unknown>;
};

export type DemoGraphNode = {
  id: string;
  type: string;
  content: string;
  displayNumber?: number;
  position: { x: number; y: number };
};

export type DemoGraphEdge = {
  id: string;
  source: string;
  target: string;
  relation?: string;
  label?: string;
};

export type DemoLog = {
  schema_version: string;
  session_id: string;
  condition: string;
  language: DemoLang;
  final_mode: IdeationMode;
  summary: SessionSummaryData | null;
  graph: { nodes: DemoGraphNode[]; edges: DemoGraphEdge[] };
  chat_history: { role: string; text: string }[];
  events: DemoEvent[];
};

// ── Replayed UI state ─────────────────────────────────────

export type DemoMessageSubtype = "challenger" | "auto_action";

export type DemoChatEntry = {
  id: string;
  role: "user" | "assistant" | "system";
  text: string;
  attachedNodes?: DemoAttachedNode[];
  nodeCandidates?: LlmNodeCandidate[];
  messageSubtype?: DemoMessageSubtype;
  autoActionFn?: string;
};
