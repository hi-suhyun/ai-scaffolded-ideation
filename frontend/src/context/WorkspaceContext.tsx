import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useRef,
  useState,
  type ReactNode,
} from "react";
import {
  addEdge,
  applyEdgeChanges,
  applyNodeChanges,
  reconnectEdge,
  MarkerType,
  type Connection,
  type Edge,
  type EdgeChange,
  type Node,
  type OnConnect,
  type OnEdgesChange,
  type OnNodesChange,
} from "@xyflow/react";
import { useLanguage } from "./LanguageContext";

const EDGE_DEFAULTS = {
  type: "deletable",
  markerEnd: { type: MarkerType.ArrowClosed, color: "#B8B6AE", width: 16, height: 16 },
  style: { strokeWidth: 1.5, stroke: "#B8B6AE" },
} as const;
import {
  createSession,
  finishSession,
  logEvent,
  requestModeSwitchReflection,
  sendAutoAction,
  sendMessage,
} from "../lib/api";
import {
  downloadSessionLogFile,
  makeLogEntry,
  type SessionLogEntry,
  type SessionLogFile,
} from "../lib/sessionLog";
import type {
  ActivityMetrics,
  AttachedNode,
  CanvasGraph,
  CanvasNodeType,
  ChatHistoryItem,
  IdeationMode,
  LlmNodeCandidate,
  RecentEvent,
  ScoreSnapshot,
  SessionCondition,
  SessionEventType,
  SessionSummaryData,
} from "../types/api";

// ── ReactFlow node data ───────────────────────────────────

export type CanvasNodeData = {
  content: string;
  displayNumber?: number;
  score?: { novelty?: number; feasibility?: number; clarity?: number };
};

const NODE_TYPE_LABEL: Record<string, string> = {
  idea: "IDEA",
  question: "QUESTION",
  assumption: "ASSUMPTION",
  constraint: "CONSTRAINT",
  cluster: "CLUSTER",
};

export function getNodeDisplayLabel(node: Node): string {
  const data = node.data as CanvasNodeData;
  return formatNodeDisplayLabel(node.type ?? "idea", data.displayNumber);
}

export function formatNodeDisplayLabel(
  nodeType: string,
  displayNumber?: number,
): string {
  const typeLabel = NODE_TYPE_LABEL[nodeType] ?? nodeType.toUpperCase();
  return `${typeLabel} ${displayNumber ?? "?"}`;
}

// ── Chat ──────────────────────────────────────────────────

export type AttachedNodeSummary = {
  id: string;
  label: string;
  content: string;
  type: string;
};

export type ChatMessageSubtype = "challenger" | "auto_action" | "mode_switch";

export type ChatEntry = {
  id: string;
  role: "user" | "assistant" | "system";
  text: string;
  attachedNodes?: AttachedNodeSummary[];
  nodeCandidates?: LlmNodeCandidate[];
  pendingSuggestedMode?: IdeationMode;
  sourceAttachedNodeIds?: string[];
  messageSubtype?: ChatMessageSubtype;
  autoActionFn?: string;
};

// ── Context value ─────────────────────────────────────────

type WorkspaceContextValue = {
  sessionId: string | null;
  mode: IdeationMode;
  condition: SessionCondition;
  setMode: (mode: IdeationMode) => void;
  startTime: number;
  isFinished: boolean;
  summary: SessionSummaryData | null;
  summaryOpen: boolean;
  openSummary: () => void;
  closeSummary: () => void;

  nodes: Node[];
  edges: Edge[];
  onNodesChange: OnNodesChange;
  onEdgesChange: OnEdgesChange;
  onConnect: OnConnect;
  onEdgeReconnect: (oldEdge: Edge, newConnection: Connection) => void;
  attachedNodeIds: string[];
  toggleAttach: (id: string) => void;
  clearAttached: () => void;
  lastAddedNodeId: string | null;
  addCandidateToCanvas: (candidate: LlmNodeCandidate, parentNodeIds?: string[]) => void;
  dismissCandidate: (candidate: LlmNodeCandidate) => void;
  addNodeDirectly: (
    content: string,
    type?: CanvasNodeType,
    position?: { x: number; y: number },
  ) => void;
  addChildNode: (parentId: string, content: string, type?: CanvasNodeType) => void;
  editingNodeId: string | null;
  startEditingNode: (id: string) => void;
  stopEditingNode: () => void;
  updateNodeContent: (id: string, content: string) => void;

  messages: ChatEntry[];
  isLoading: boolean;
  sendUserMessage: (text: string) => Promise<void>;
  confirmModeSwitch: (suggestedMode: IdeationMode) => void;
  dismissModeSuggestion: (messageId: string) => void;

  finishCurrentSession: () => Promise<void>;
  downloadSessionLog: () => void;
};

const WorkspaceContext = createContext<WorkspaceContextValue | null>(null);

// ── Helpers ───────────────────────────────────────────────

function toApiGraph(nodes: Node[], edges: Edge[]): CanvasGraph {
  return {
    nodes: nodes.map((n) => ({
      id: n.id,
      type: (n.type ?? "idea") as CanvasNodeType,
      content: (n.data as CanvasNodeData).content,
      displayNumber: (n.data as CanvasNodeData).displayNumber,
      position: n.position,
      score: (n.data as CanvasNodeData).score,
    })),
    edges: edges.map((e) => ({
      id: e.id,
      source: e.source,
      target: e.target,
      relation: (e.data as { relation?: string })?.relation as "expands" ?? "expands",
      label: (e.data as { label?: string })?.label,
    })),
  };
}

function toChatHistory(messages: ChatEntry[]): ChatHistoryItem[] {
  return messages
    .filter((m) => m.role === "user" || m.role === "assistant")
    .map((m) => ({ role: m.role as "user" | "assistant", text: m.text }));
}

function computeScores(nodes: Node[], edges: Edge[]): ScoreSnapshot {
  const ideaNodes = nodes.filter((n) => n.type !== "cluster");
  const avgNovelty =
    ideaNodes.length > 0
      ? ideaNodes.reduce(
          (sum, n) => sum + ((n.data as CanvasNodeData).score?.novelty ?? 0.5),
          0,
        ) / ideaNodes.length
      : 0.5;

  const maxEdges = nodes.length > 1 ? nodes.length * (nodes.length - 1) : 1;
  const graphDensity = edges.length / maxEdges;

  return {
    average_novelty: avgNovelty,
    graph_density: graphDensity,
    clusterability: graphDensity > 0.3 ? 0.75 : 0.2,
    divergence_quality: avgNovelty * 0.6 + (1 - graphDensity) * 0.4,
    perspective_coverage: Math.min(nodes.length / 8, 1),
    fixation_risk: graphDensity > 0.5 ? 0.7 : 0.2,
  };
}

const RECENT_CANVAS_EVENT_TYPES = new Set<SessionEventType>([
  "node_created",
  "node_updated",
  "node_deleted",
  "node_candidate_accepted",
  "node_candidate_dismissed",
]);

function isRecentCanvasEventType(
  eventType: SessionEventType,
): eventType is Extract<SessionEventType, RecentEvent["event_type"]> {
  return RECENT_CANVAS_EVENT_TYPES.has(eventType);
}


// ── Provider ──────────────────────────────────────────────

export function WorkspaceProvider({
  children,
  condition = "experimental",
}: {
  children: ReactNode;
  condition?: SessionCondition;
}) {
  const { lang } = useLanguage();
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [mode, setModeState] = useState<IdeationMode>("diverge");
  const [startTime] = useState<number>(() => Date.now());
  const [isFinished, setIsFinished] = useState(false);
  const [summary, setSummary] = useState<SessionSummaryData | null>(null);
  // After finishing, the summary modal can be temporarily dismissed to review
  // the (now read-only) chat and canvas, then reopened.
  const [summaryOpen, setSummaryOpen] = useState(true);

  const [nodes, setNodes] = useState<Node[]>([]);
  const [edges, setEdges] = useState<Edge[]>([]);
  const [attachedNodeIds, setAttachedNodeIds] = useState<string[]>([]);
  const [editingNodeId, setEditingNodeId] = useState<string | null>(null);
  const [lastAddedNodeId, setLastAddedNodeId] = useState<string | null>(null);

  const [messages, setMessages] = useState<ChatEntry[]>([]);
  const [isLoading, setIsLoading] = useState(false);

  const [recentEvents, setRecentEvents] = useState<RecentEvent[]>([]);

  const modeSwitchPromptShown = useRef(false);
  const nextNodeDisplayNumber = useRef(1);

  const getElapsed = useCallback(
    () => Math.floor((Date.now() - startTime) / 1000),
    [startTime],
  );

  // Canonical client-side session log (downloaded as JSON when the session ends).
  const eventLogRef = useRef<SessionLogEntry[]>([]);

  const appendLog = useCallback(
    (
      eventType: string,
      eventMode: IdeationMode,
      payload: Record<string, unknown> = {},
    ) => {
      eventLogRef.current.push(
        makeLogEntry(eventType, eventMode, getElapsed(), payload),
      );
    },
    [getElapsed],
  );

  const appendRecentEvent = useCallback(
    (eventType: RecentEvent["event_type"], elapsed: number, fn?: string) => {
      setRecentEvents((prev) => {
        const event: RecentEvent = { event_type: eventType, elapsed_seconds: elapsed };
        if (fn) event.function = fn;
        const next: RecentEvent[] = [...prev, event];
        return next.length > 15 ? next.slice(-15) : next;
      });
    },
    [],
  );

  const pushRecentEvent = useCallback(
    (eventType: RecentEvent["event_type"], fn?: string) =>
      appendRecentEvent(eventType, getElapsed(), fn),
    [appendRecentEvent, getElapsed],
  );

  const recordCanvasEvent = useCallback(
    (
      sid: string,
      eventType: SessionEventType,
      currentMode: IdeationMode,
      payload: Record<string, unknown>,
    ) => {
      const elapsed = getElapsed();
      if (isRecentCanvasEventType(eventType)) {
        appendRecentEvent(eventType, elapsed);
      }
      eventLogRef.current.push(
        makeLogEntry(eventType, currentMode, elapsed, payload),
      );
      // Best-effort server log (no-op on stateless backends).
      logEvent(sid, {
        event_type: eventType,
        timestamp: new Date().toISOString(),
        elapsed_seconds: elapsed,
        mode: currentMode,
        payload,
      }).catch(console.error);
    },
    [appendRecentEvent, getElapsed],
  );

  // Init session
  useEffect(() => {
    createSession({ mode: "diverge", condition })
      .then((res) => {
        setSessionId(res.session_id);
        appendLog("session_started", "diverge", {
          session_id: res.session_id,
          condition,
          language: lang,
        });
      })
      .catch(console.error);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // ── Canvas ops ──────────────────────────────────────────

  const onNodesChange: OnNodesChange = useCallback(
    (changes) => {
      setNodes((nds) => {
        const removals = changes.filter((c) => c.type === "remove");
        if (removals.length > 0 && sessionId) {
          removals.forEach((c) => {
            const node = nds.find((n) => n.id === c.id);
            if (!node) return;
            recordCanvasEvent(sessionId, "node_deleted", mode, {
              node: {
                id: node.id,
                type: node.type ?? "idea",
                content: (node.data as CanvasNodeData).content,
              },
              source: "user_canvas",
            });
          });
        }
        return applyNodeChanges(changes, nds);
      });
    },
    [sessionId, mode, recordCanvasEvent],
  );

  const onEdgesChange: OnEdgesChange = useCallback(
    (changes) => {
      setEdges((eds) => {
        const removals = changes.filter(
          (change): change is Extract<EdgeChange, { type: "remove" }> =>
            change.type === "remove",
        );

        if (removals.length > 0 && sessionId) {
          removals.forEach((change) => {
            const edge = eds.find((e) => e.id === change.id);
            if (!edge) return;
            recordCanvasEvent(sessionId, "edge_deleted", mode, {
              edge: {
                id: edge.id,
                source: edge.source,
                target: edge.target,
                relation: (edge.data as { relation?: string })?.relation ?? "expands",
              },
              source: "user_canvas",
            });
          });
        }

        return applyEdgeChanges(changes, eds);
      });
    },
    [sessionId, mode, recordCanvasEvent],
  );

  const onConnect: OnConnect = useCallback(
    (connection: Connection) => {
      const newEdge: Edge = {
        ...EDGE_DEFAULTS,
        ...connection,
        id: `edge_${connection.source}_${connection.target}_${Date.now()}`,
        data: { relation: "expands" },
      };

      setEdges((eds) => {
        const nextEdges = addEdge(newEdge, eds);
        const wasAdded = nextEdges.length > eds.length;

        if (wasAdded && sessionId && connection.source && connection.target) {
          recordCanvasEvent(sessionId, "edge_created", mode, {
            edge: {
              id: newEdge.id,
              source: connection.source,
              target: connection.target,
              relation: "expands",
            },
            source: "user_canvas",
          });
        }

        return nextEdges;
      });
    },
    [sessionId, mode, recordCanvasEvent],
  );

  const onEdgeReconnect = useCallback(
    (oldEdge: Edge, newConnection: Connection) =>
      setEdges((eds) => reconnectEdge(oldEdge, newConnection, eds)),
    [],
  );

  const toggleAttach = useCallback((id: string) => {
    setAttachedNodeIds((prev) =>
      prev.includes(id) ? prev.filter((i) => i !== id) : [...prev, id],
    );
  }, []);

  const clearAttached = useCallback(() => setAttachedNodeIds([]), []);

  const addCandidateToCanvas = useCallback(
    (candidate: LlmNodeCandidate, currentNodes: Node[], currentMode: IdeationMode, sid: string | null, parentNodeIds?: string[]) => {
      const id = `node_${Date.now()}_${Math.random().toString(36).slice(2, 5)}`;

      // 부모 노드 결정: 첨부 노드 → suggestedRelations 순으로 fallback
      const primaryParentId =
        parentNodeIds?.[0] ??
        candidate.suggestedRelations?.find((rel) =>
          currentNodes.some((n) => n.id === rel.targetNodeId),
        )?.targetNodeId;
      const firstParent = primaryParentId
        ? currentNodes.find((n) => n.id === primaryParentId)
        : null;

      let position: { x: number; y: number };
      const H_GAP = 400; // 노드 간 수평 간격
      const V_GAP = 240; // 형제 노드 간 수직 간격

      if (firstParent) {
        const rightX = firstParent.position.x + H_GAP;
        // 부모 기준 아래쪽에 있는 같은 열 노드만 카운트
        const siblingCount = currentNodes.filter(
          (n) =>
            Math.abs(n.position.x - rightX) < 120 &&
            n.position.y >= firstParent.position.y,
        ).length;
        position = {
          x: rightX,
          y: firstParent.position.y + siblingCount * V_GAP,
        };
      } else {
        const maxX = currentNodes.length > 0
          ? Math.max(...currentNodes.map((n) => n.position.x))
          : 100;
        const rightmostNodes = currentNodes.filter(
          (n) => Math.abs(n.position.x - maxX) < 120,
        );
        position = {
          x: maxX + H_GAP,
          y: rightmostNodes.length > 0
            ? rightmostNodes[rightmostNodes.length - 1].position.y
            : 100,
        };
      }

      const newNode: Node = {
        id,
        type: candidate.type,
        position,
        data: {
          content: candidate.content,
          displayNumber: nextNodeDisplayNumber.current++,
        },
      };

      setNodes((prev) => [...prev, newNode]);
      setLastAddedNodeId(id);

      const newEdges: Edge[] = [];

      if (candidate.suggestedRelations?.length) {
        candidate.suggestedRelations.forEach((rel) => {
          // 실제 캔버스에 존재하는 노드만 연결
          const parentExists = currentNodes.some((n) => n.id === rel.targetNodeId);
          if (!parentExists) return;
          newEdges.push({
            ...EDGE_DEFAULTS,
            id: `edge_${rel.targetNodeId}_${id}`,
            source: rel.targetNodeId, // 기존 노드(부모) → source
            target: id,               // 새 노드(자식)  → target
            data: { relation: rel.relation, label: rel.label },
          });
        });
      }

      if (parentNodeIds?.length) {
        parentNodeIds.forEach((parentId) => {
          const parentExists = currentNodes.some((n) => n.id === parentId);
          if (!parentExists) return;
          const alreadyLinked = newEdges.some(
            (e) => (e.source === parentId && e.target === id) || (e.source === id && e.target === parentId),
          );
          if (!alreadyLinked) {
            newEdges.push({
              ...EDGE_DEFAULTS,
              id: `edge_${parentId}_${id}`,
              source: parentId,
              target: id,
              data: { relation: "expands" },
            });
          }
        });
      }

      if (newEdges.length) {
        setEdges((prev) => [...prev, ...newEdges]);
      }

      if (sid) {
        recordCanvasEvent(sid, "node_candidate_accepted", currentMode, {
          node: { id, type: candidate.type, content: candidate.content },
          clientTempId: candidate.clientTempId,
        });
      }
    },
    [recordCanvasEvent],
  );

  const dismissCandidate = useCallback(
    (candidate: LlmNodeCandidate, currentMode: IdeationMode, sid: string | null) => {
      if (sid) {
        recordCanvasEvent(sid, "node_candidate_dismissed", currentMode, {
          clientTempId: candidate.clientTempId,
          content: candidate.content,
        });
      }
    },
    [recordCanvasEvent],
  );

  const addNodeDirectly = useCallback(
    (
      content: string,
      type: CanvasNodeType = "idea",
      requestedPosition?: { x: number; y: number },
    ) => {
      const id = `node_${Date.now()}_${Math.random().toString(36).slice(2, 5)}`;
      const displayNumber = nextNodeDisplayNumber.current++;
      setNodes((prev) => {
        const position =
          requestedPosition ?? {
            x: 120 + (prev.length % 4) * 260,
            y: 100 + Math.floor(prev.length / 4) * 180,
          };
        return [
          ...prev,
          {
            id,
            type,
            position,
            data: {
              content,
              displayNumber,
            },
          },
        ];
      });
      setLastAddedNodeId(id);
      setEditingNodeId(id);
      if (sessionId) {
        recordCanvasEvent(sessionId, "node_created", mode, {
          node: { id, type, content },
          source: "user_canvas",
        });
      }
    },
    [sessionId, mode, recordCanvasEvent],
  );

  const addChildNode = useCallback(
    (parentId: string, content: string, type: CanvasNodeType = "idea") => {
      const parent = nodes.find((n) => n.id === parentId);
      if (!parent) return;

      const H_GAP = 400;
      const V_GAP = 240;
      const rightX = parent.position.x + H_GAP;
      const siblingCount = nodes.filter(
        (n) =>
          Math.abs(n.position.x - rightX) < 120 &&
          n.position.y >= parent.position.y,
      ).length;
      const position = {
        x: rightX,
        y: parent.position.y + siblingCount * V_GAP,
      };

      const id = `node_${Date.now()}_${Math.random().toString(36).slice(2, 5)}`;
      const displayNumber = nextNodeDisplayNumber.current++;
      const newNode: Node = {
        id,
        type,
        position,
        data: { content, displayNumber },
      };
      const newEdge: Edge = {
        ...EDGE_DEFAULTS,
        id: `edge_${parentId}_${id}`,
        source: parentId,
        target: id,
        data: { relation: "expands" },
      };

      setNodes((prev) => [...prev, newNode]);
      setEdges((prev) => [...prev, newEdge]);
      setLastAddedNodeId(id);
      setEditingNodeId(id);

      if (sessionId) {
        recordCanvasEvent(sessionId, "node_created", mode, {
          node: { id, type, content },
          source: "user_canvas_child",
          parent_id: parentId,
        });
      }
    },
    [nodes, sessionId, mode, recordCanvasEvent],
  );

  const startEditingNode = useCallback((id: string) => {
    setEditingNodeId(id);
  }, []);

  const stopEditingNode = useCallback(() => {
    setEditingNodeId(null);
  }, []);

  const updateNodeContent = useCallback(
    (id: string, content: string) => {
      const trimmedContent = content.trim();
      if (!trimmedContent) return;

      let updatedNodeType: CanvasNodeType = "idea";
      setNodes((prev) =>
        prev.map((node) => {
          if (node.id !== id) return node;
          const data = node.data as CanvasNodeData;
          updatedNodeType = (node.type ?? "idea") as CanvasNodeType;
          return {
            ...node,
            data: {
              ...data,
              content: trimmedContent,
            },
          };
        }),
      );
      setEditingNodeId(null);

      if (sessionId) {
        recordCanvasEvent(sessionId, "node_updated", mode, {
          node: { id, content: trimmedContent, type: updatedNodeType },
          source: "user_canvas",
        });
      }
    },
    [sessionId, mode, recordCanvasEvent],
  );

  const setMode = useCallback(
    (next: IdeationMode) => {
      setModeState(next);
      modeSwitchPromptShown.current = false;
    },
    [],
  );

  // ── Mode switch reflection (judge-driven) ───────────────
  // The LLM auto-action judge decides when a phase switch is worth suggesting
  // (action === "mode_switch"); the frontend just routes that decision to the
  // reflection endpoint. modeSwitchPromptShown limits it to once per phase
  // (reset on setMode / confirmModeSwitch).

  const requestModeSwitchFromJudge = useCallback(
    async (
      currentNodes: Node[],
      currentEdges: Edge[],
      currentMode: IdeationMode,
      suggestedMode: IdeationMode,
      sid: string,
      msgs: ChatEntry[],
      responseLanguage: typeof lang,
      reason: string,
    ) => {
      if (modeSwitchPromptShown.current) return;
      if (suggestedMode === currentMode) return;

      modeSwitchPromptShown.current = true;

      try {
        const res = await requestModeSwitchReflection(sid, {
          mode: currentMode,
          suggested_mode: suggestedMode,
          responseLanguage,
          trigger: {
            id: `ms_${Date.now()}`,
            condition: "llm_judge_phase_readiness",
            reason: reason || "",
            score_snapshot: computeScores(currentNodes, currentEdges),
            related_node_ids: currentNodes.slice(0, 3).map((n) => n.id),
          },
          graph: toApiGraph(currentNodes, currentEdges),
          chat_history: toChatHistory(msgs),
        });

        setMessages((prev) => [
          ...prev,
          {
            id: res.message_id,
            role: "assistant",
            text: res.assistant.text,
            nodeCandidates: [],
            pendingSuggestedMode: res.suggested_mode,
            messageSubtype: "mode_switch",
          },
        ]);
        appendLog("mode_switch_suggested", currentMode, {
          message_id: res.message_id,
          suggested_mode: res.suggested_mode,
          reason,
          text: res.assistant.text,
        });
      } catch (err) {
        console.error("mode-switch-reflection failed", err);
      }
    },
    [appendLog],
  );

  // ── Canvas-change mode-switch check ─────────────────────

  const latestRef = useRef({
    nodes,
    edges,
    mode,
    messages,
    sessionId,
    isLoading,
    recentEvents,
    attachedNodeIds,
    lang,
    condition,
  });
  useEffect(() => {
    latestRef.current = {
      nodes,
      edges,
      mode,
      messages,
      sessionId,
      isLoading,
      recentEvents,
      attachedNodeIds,
      lang,
      condition,
    };
  });

  // ── Send message ────────────────────────────────────────

  const sendUserMessage = useCallback(
    async (text: string) => {
      const {
        nodes: currentNodes,
        edges: currentEdges,
        mode: currentMode,
        messages: currentMessages,
        sessionId: sid,
        isLoading: loading,
        recentEvents: currentRecentEvents,
        attachedNodeIds: currentAttachedIds,
        lang: responseLanguage,
        condition: currentCondition,
      } = latestRef.current;
      if (!sid || loading) return;

      const attached: AttachedNode[] = currentAttachedIds
        .map((id) => {
          const n = currentNodes.find((nd) => nd.id === id);
          if (!n) return null;
          const d = n.data as CanvasNodeData;
          return {
            id: n.id,
            content: d.content,
            type: (n.type ?? "idea") as CanvasNodeType,
            score: d.score,
            connectedNodeIds: currentEdges
              .filter((e) => e.source === n.id || e.target === n.id)
              .map((e) => (e.source === n.id ? e.target : e.source)),
          };
        })
        .filter(Boolean) as AttachedNode[];

      const userEntry: ChatEntry = {
        id: `user_${Date.now()}`,
        role: "user",
        text,
        attachedNodes: attached.map((n) => {
          const sourceNode = currentNodes.find((node) => node.id === n.id);
          return {
            id: n.id,
            label: sourceNode ? getNodeDisplayLabel(sourceNode) : n.id,
            content: n.content,
            type: n.type ?? "idea",
          };
        }),
      };
      setMessages((prev) => [...prev, userEntry]);
      appendLog("user_message_sent", currentMode, {
        message: text,
        attached_nodes: userEntry.attachedNodes,
      });
      clearAttached();
      setIsLoading(true);

      const snapshotMsgs = [...currentMessages, userEntry];

      const elapsedNow = getElapsed();
      appendRecentEvent("message_sent", elapsedNow);
      const updatedRecentEvents: RecentEvent[] = [
        ...currentRecentEvents,
        { event_type: "message_sent" as const, elapsed_seconds: elapsedNow },
      ].slice(-15);

      const nodeTypeCounts = currentNodes.reduce<Record<string, number>>((acc, n) => {
        const t = (n.type ?? "idea") as string;
        acc[t] = (acc[t] ?? 0) + 1;
        return acc;
      }, {});

      const activityMetrics: ActivityMetrics = {
        total_nodes: currentNodes.length,
        total_edges: currentEdges.length,
        elapsed_seconds: elapsedNow,
        message_count: currentMessages.filter((m) => m.role === "user").length,
        node_type_counts: nodeTypeCounts,
        recent_events: updatedRecentEvents,
      };

      try {
        const res = await sendMessage(sid, {
          mode: currentMode,
          message: text,
          responseLanguage,
          condition: currentCondition,
          attached_nodes: attached,
          graph: toApiGraph(currentNodes, currentEdges),
          chat_history: toChatHistory(snapshotMsgs),
          activity_metrics: activityMetrics,
        });

        setMessages((prev) => [
          ...prev,
          {
            id: res.message_id,
            role: "assistant",
            text: res.assistant.text,
            nodeCandidates: res.assistant.node_candidates,
            sourceAttachedNodeIds: attached.map((n) => n.id),
          },
        ]);
        appendLog("assistant_response_received", currentMode, {
          message_id: res.message_id,
          text: res.assistant.text,
          node_candidates: res.assistant.node_candidates,
          auto_action_suggestion: res.auto_action_suggestion,
        });

        // Baseline condition has no scaffolding: skip the auto-action judge and
        // mode-switch reflection entirely. (The backend also returns no
        // suggestion for baseline, so this is belt-and-suspenders.)
        const suggestion =
          currentCondition === "baseline" ? null : res.auto_action_suggestion;
        setTimeout(async () => {
          if (suggestion?.action === "mode_switch" && suggestion.suggested_mode) {
            void requestModeSwitchFromJudge(
              currentNodes,
              currentEdges,
              currentMode,
              suggestion.suggested_mode,
              sid,
              snapshotMsgs,
              responseLanguage,
              suggestion.reason,
            );
          } else if (suggestion?.action && suggestion.action !== "mode_switch") {
            const autoActionFn = suggestion.action;
            try {
              const actionRes = await sendAutoAction(sid, {
                mode: currentMode,
                function: autoActionFn,
                responseLanguage,
                trigger: {
                  id: `trigger_${Date.now()}`,
                  condition: "llm_judge",
                  reason: suggestion.reason,
                  score_snapshot: {},
                  related_node_ids: [],
                },
                graph: toApiGraph(currentNodes, currentEdges),
              });
              pushRecentEvent("auto_action_triggered", actionRes.used_function);
              appendLog("auto_action_triggered", currentMode, {
                message_id: actionRes.message_id,
                function: actionRes.used_function,
                reason: suggestion.reason,
                text: actionRes.assistant.text,
                node_candidates: actionRes.assistant.node_candidates,
              });
              setMessages((prev) => [
                ...prev,
                {
                  id: actionRes.message_id,
                  role: "assistant",
                  text: actionRes.assistant.text,
                  nodeCandidates: actionRes.assistant.node_candidates,
                  messageSubtype: actionRes.used_function === "challenger" ? "challenger" : "auto_action",
                  autoActionFn: actionRes.used_function,
                },
              ]);
            } catch (err) {
              console.error("auto-action failed", err);
            }
          }
        }, 800);
      } catch (err) {
        setMessages((prev) => [
          ...prev,
          {
            id: `err_${Date.now()}`,
            role: "system",
            text: err instanceof Error ? err.message : "오류가 발생했습니다.",
          },
        ]);
      } finally {
        setIsLoading(false);
      }
    },
    [clearAttached, getElapsed, appendRecentEvent, pushRecentEvent, appendLog, requestModeSwitchFromJudge],
  );

  const confirmModeSwitch = useCallback(
    (suggestedMode: IdeationMode) => {
      appendLog("mode_switch_confirmed", suggestedMode, {
        suggested_mode: suggestedMode,
      });
      setModeState(suggestedMode);
      modeSwitchPromptShown.current = false;
    },
    [appendLog],
  );

  const dismissModeSuggestion = useCallback((messageId: string) => {
    setMessages((prev) =>
      prev.map((m) => (m.id === messageId ? { ...m, pendingSuggestedMode: undefined } : m)),
    );
  }, []);

  // ── Finish ──────────────────────────────────────────────

  const buildLogFile = useCallback(
    (finalSummary: SessionSummaryData | null): SessionLogFile => {
      const now = Date.now();
      return {
        schema_version: "1.0",
        session_id: sessionId,
        participant_id: null,
        condition,
        language: lang,
        started_at: new Date(startTime).toISOString(),
        finished_at: new Date(now).toISOString(),
        duration_seconds: Math.floor((now - startTime) / 1000),
        final_mode: mode,
        summary: finalSummary,
        graph: toApiGraph(nodes, edges),
        chat_history: toChatHistory(messages),
        events: [...eventLogRef.current],
      };
    },
    [sessionId, condition, lang, startTime, mode, nodes, edges, messages],
  );

  const downloadSessionLog = useCallback(() => {
    downloadSessionLogFile(buildLogFile(summary));
  }, [buildLogFile, summary]);

  const openSummary = useCallback(() => setSummaryOpen(true), []);
  const closeSummary = useCallback(() => setSummaryOpen(false), []);

  const finishCurrentSession = useCallback(async () => {
    if (!sessionId) return;
    const duration = Math.floor((Date.now() - startTime) / 1000);

    let finalSummary: SessionSummaryData | null = null;
    try {
      const res = await finishSession(sessionId, {
        responseLanguage: lang,
        graph: toApiGraph(nodes, edges),
        chat_history: toChatHistory(messages),
        session_duration_seconds: duration,
      });
      finalSummary = res.summary;
      setSummary(res.summary);
    } catch (err) {
      console.error("finish failed", err);
    } finally {
      appendLog("session_finished", mode, {
        duration_seconds: duration,
        summary: finalSummary,
      });
      // Auto-download the full session log, then reveal the summary screen
      // (which also offers a manual re-download button as a fallback).
      try {
        downloadSessionLogFile(buildLogFile(finalSummary));
      } catch (err) {
        console.error("session log download failed", err);
      }
      setIsFinished(true);
    }
  }, [sessionId, startTime, nodes, edges, messages, lang, mode, appendLog, buildLogFile]);

  // ── Stable wrappers for canvas ops that need current state ─

  const addCandidateToCanvasStable = useCallback(
    (candidate: LlmNodeCandidate, parentNodeIds?: string[]) =>
      addCandidateToCanvas(candidate, nodes, mode, sessionId, parentNodeIds),
    [addCandidateToCanvas, nodes, mode, sessionId],
  );

  const dismissCandidateStable = useCallback(
    (candidate: LlmNodeCandidate) => dismissCandidate(candidate, mode, sessionId),
    [dismissCandidate, mode, sessionId],
  );

  const value: WorkspaceContextValue = {
    sessionId,
    mode,
    condition,
    setMode,
    startTime,
    isFinished,
    summary,
    summaryOpen,
    openSummary,
    closeSummary,
    nodes,
    edges,
    onNodesChange,
    onEdgesChange,
    onConnect,
    onEdgeReconnect,
    attachedNodeIds,
    toggleAttach,
    clearAttached,
    lastAddedNodeId,
    addCandidateToCanvas: addCandidateToCanvasStable,
    dismissCandidate: dismissCandidateStable,
    addNodeDirectly,
    addChildNode,
    editingNodeId,
    startEditingNode,
    stopEditingNode,
    updateNodeContent,
    messages,
    isLoading,
    sendUserMessage,
    confirmModeSwitch,
    dismissModeSuggestion,
    finishCurrentSession,
    downloadSessionLog,
  };

  return (
    <WorkspaceContext.Provider value={value}>
      {children}
    </WorkspaceContext.Provider>
  );
}

export function useWorkspace() {
  const ctx = useContext(WorkspaceContext);
  if (!ctx) throw new Error("useWorkspace must be used within WorkspaceProvider");
  return ctx;
}
