import type {
  CanvasGraph,
  ChatHistoryItem,
  IdeationMode,
  SessionCondition,
  SessionSummaryData,
} from "../types/api";

// Client-side session log. The frontend is the source of truth for the user
// study log so that the backend can run statelessly (e.g. on Vercel serverless)
// without durable storage. The full log is downloaded as a JSON file when the
// session ends.

export type SessionLogEntry = {
  event_id: string;
  event_type: string;
  timestamp: string;
  elapsed_seconds: number;
  mode: IdeationMode;
  payload: Record<string, unknown>;
};

export type SessionLogFile = {
  schema_version: string;
  session_id: string | null;
  participant_id: string | null;
  condition: SessionCondition;
  language: string;
  started_at: string;
  finished_at: string;
  duration_seconds: number;
  final_mode: IdeationMode;
  summary: SessionSummaryData | null;
  graph: CanvasGraph;
  chat_history: ChatHistoryItem[];
  events: SessionLogEntry[];
};

let counter = 0;

export function makeLogEntry(
  eventType: string,
  mode: IdeationMode,
  elapsedSeconds: number,
  payload: Record<string, unknown> = {},
): SessionLogEntry {
  counter += 1;
  return {
    event_id: `evt_${Date.now().toString(36)}_${counter}`,
    event_type: eventType,
    timestamp: new Date().toISOString(),
    elapsed_seconds: elapsedSeconds,
    mode,
    payload,
  };
}

export function downloadSessionLogFile(file: SessionLogFile): void {
  const idPart = (file.participant_id || file.session_id || "session").replace(
    /[^a-zA-Z0-9_-]/g,
    "",
  );
  const stamp = new Date().toISOString().replace(/[:.]/g, "-");
  const filename = `ideation-log_${idPart}_${stamp}.json`;

  const blob = new Blob([JSON.stringify(file, null, 2)], {
    type: "application/json",
  });
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = filename;
  document.body.appendChild(anchor);
  anchor.click();
  document.body.removeChild(anchor);
  // Revoke a tick later so the download has time to start.
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
