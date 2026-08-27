import type {
  AutoActionRequest,
  AutoActionResponse,
  CanvasGraph,
  CreateSessionRequest,
  CreateSessionResponse,
  FinishSessionRequest,
  FinishSessionResponse,
  IdeationMode,
  LogEventRequest,
  LogEventResponse,
  ModeSwitchReflectionRequest,
  ModeSwitchReflectionResponse,
  SendMessageRequest,
  SendMessageResponse,
  SessionCondition,
} from "../types/api";

const BASE = import.meta.env.VITE_API_BASE_URL ?? "";

async function request<T>(path: string, init: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...init,
  });
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(
      (body as { error?: { message?: string } })?.error?.message ??
        `Request failed: ${res.status}`,
    );
  }
  return res.json() as Promise<T>;
}

export function createSession(opts: {
  mode?: IdeationMode;
  condition?: SessionCondition;
  participant_id?: string;
  initial_graph?: CanvasGraph;
}): Promise<CreateSessionResponse> {
  const body: CreateSessionRequest = {
    mode: opts.mode ?? "diverge",
    condition: opts.condition ?? "experimental",
    participant_id: opts.participant_id,
    initial_graph: opts.initial_graph ?? { nodes: [], edges: [] },
  };
  return request("/api/sessions", { method: "POST", body: JSON.stringify(body) });
}

export function sendMessage(
  sessionId: string,
  payload: SendMessageRequest,
): Promise<SendMessageResponse> {
  return request(`/api/sessions/${sessionId}/messages`, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function sendAutoAction(
  sessionId: string,
  payload: AutoActionRequest,
): Promise<AutoActionResponse> {
  return request(`/api/sessions/${sessionId}/auto-actions`, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function requestModeSwitchReflection(
  sessionId: string,
  payload: ModeSwitchReflectionRequest,
): Promise<ModeSwitchReflectionResponse> {
  return request(`/api/sessions/${sessionId}/mode-switch-reflection`, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function finishSession(
  sessionId: string,
  payload: FinishSessionRequest,
): Promise<FinishSessionResponse> {
  return request(`/api/sessions/${sessionId}/finish`, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function logEvent(
  sessionId: string,
  payload: LogEventRequest,
): Promise<LogEventResponse> {
  return request(`/api/sessions/${sessionId}/events`, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}
