import { useCallback, useEffect, useMemo, useState } from "react";
import type { Edge, MarkerType, Node } from "@xyflow/react";
import type {
  IdeationMode,
  LlmNodeCandidate,
  SessionSummaryData,
} from "../../types/api";
import type {
  DemoAttachedNode,
  DemoChatEntry,
  DemoGraphEdge,
  DemoGraphNode,
  DemoLog,
} from "./types";

// Time compression: recorded sessions run ~15 min, so we scale the real gaps
// between events down to something watchable and clamp them to a sane range.
const SPEED = 0.18;
const MIN_DELAY_MS = 450;
const MAX_DELAY_MS = 3200;
const FIRST_DELAY_MS = 500;

const EDGE_STYLE = { strokeWidth: 1.5, stroke: "#B8B6AE" } as const;
const EDGE_MARKER = {
  type: "arrowclosed" as unknown as MarkerType,
  color: "#B8B6AE",
  width: 16,
  height: 16,
};

function clamp(value: number, min: number, max: number): number {
  return Math.max(min, Math.min(max, value));
}

function toFlowNode(
  node: Pick<DemoGraphNode, "id" | "type" | "content">,
  position: { x: number; y: number },
  displayNumber: number | undefined,
): Node {
  return {
    id: node.id,
    type: node.type,
    position,
    data: { content: node.content, displayNumber },
  };
}

function toFlowEdge(edge: {
  id: string;
  source: string;
  target: string;
  relation?: string;
  label?: string;
}): Edge {
  return {
    id: edge.id,
    source: edge.source,
    target: edge.target,
    data: { relation: edge.relation, label: edge.label },
    markerEnd: EDGE_MARKER,
    style: EDGE_STYLE,
  };
}

export type DemoReplayState = {
  nodes: Node[];
  edges: Edge[];
  messages: DemoChatEntry[];
  mode: IdeationMode;
  isLoading: boolean;
  isFinished: boolean;
  summary: SessionSummaryData | null;
  elapsedSeconds: number;
  lastAddedNodeId: string | null;
  // Candidate clientTempIds the user accepted onto / dismissed from the canvas,
  // so the chat cards can reflect their outcome as the replay progresses.
  acceptedCandidateIds: ReadonlySet<string>;
  dismissedCandidateIds: ReadonlySet<string>;
  restart: () => void;
};

export function useDemoReplay(log: DemoLog): DemoReplayState {
  const [runId, setRunId] = useState(0);

  const [nodes, setNodes] = useState<Node[]>([]);
  const [edges, setEdges] = useState<Edge[]>([]);
  const [messages, setMessages] = useState<DemoChatEntry[]>([]);
  const [mode, setMode] = useState<IdeationMode>("diverge");
  const [isLoading, setIsLoading] = useState(false);
  const [isFinished, setIsFinished] = useState(false);
  const [summary, setSummary] = useState<SessionSummaryData | null>(null);
  const [elapsedSeconds, setElapsedSeconds] = useState(0);
  const [lastAddedNodeId, setLastAddedNodeId] = useState<string | null>(null);
  const [acceptedCandidateIds, setAcceptedCandidateIds] = useState<
    ReadonlySet<string>
  >(() => new Set());
  const [dismissedCandidateIds, setDismissedCandidateIds] = useState<
    ReadonlySet<string>
  >(() => new Set());

  // Final-graph lookups: positions and display numbers only live in the final
  // snapshot, so transient create/accept events borrow them from here.
  const { posMap, numMap, finalFlowNodes, finalFlowEdges } = useMemo(() => {
    const pos = new Map<string, { x: number; y: number }>();
    const num = new Map<string, number | undefined>();
    const flowNodes: Node[] = [];
    for (const n of log.graph.nodes) {
      pos.set(n.id, n.position);
      num.set(n.id, n.displayNumber);
      flowNodes.push(toFlowNode(n, n.position, n.displayNumber));
    }
    const flowEdges = log.graph.edges.map((e: DemoGraphEdge) => toFlowEdge(e));
    return {
      posMap: pos,
      numMap: num,
      finalFlowNodes: flowNodes,
      finalFlowEdges: flowEdges,
    };
  }, [log]);

  // Candidate definitions carry the suggestedRelations needed to recreate the
  // edges that node-candidate acceptances auto-draw (those aren't logged as
  // explicit edge_created events).
  const candidateIndex = useMemo(() => {
    const map = new Map<string, LlmNodeCandidate>();
    for (const event of log.events) {
      if (
        event.event_type === "assistant_response_received" ||
        event.event_type === "auto_action_triggered"
      ) {
        const candidates =
          (event.payload.node_candidates as LlmNodeCandidate[]) ?? [];
        for (const c of candidates) map.set(c.clientTempId, c);
      }
    }
    return map;
  }, [log]);

  const restart = useCallback(() => setRunId((id) => id + 1), []);

  useEffect(() => {
    // Reset to a clean slate whenever (re)playing.
    setNodes([]);
    setEdges([]);
    setMessages([]);
    setMode("diverge");
    setIsLoading(false);
    setIsFinished(false);
    setSummary(null);
    setElapsedSeconds(0);
    setLastAddedNodeId(null);
    setAcceptedCandidateIds(new Set());
    setDismissedCandidateIds(new Set());

    let cancelled = false;
    let timer: ReturnType<typeof setTimeout> | undefined;
    let index = 0;

    // Authoritative replay state held in the effect closure; React state mirrors
    // it for rendering. This keeps the sequential edge/node reconstruction
    // deterministic (no stale-closure issues with functional updates).
    let nodeList: Node[] = [];
    let edgeList: Edge[] = [];
    let msgList: DemoChatEntry[] = [];
    const present = new Set<string>();
    const acceptedIds = new Set<string>();
    const dismissedIds = new Set<string>();
    let fallbackNumber = 900;
    let fallbackXOffset = 0;

    const pushNode = (raw: { id: string; type: string; content: string }) => {
      if (present.has(raw.id)) return;
      present.add(raw.id);
      const position =
        posMap.get(raw.id) ?? { x: 600 + (fallbackXOffset += 60), y: 360 };
      const displayNumber = numMap.has(raw.id)
        ? numMap.get(raw.id)
        : fallbackNumber++;
      nodeList = [...nodeList, toFlowNode(raw, position, displayNumber)];
      setNodes(nodeList);
      setLastAddedNodeId(raw.id);
    };

    const removeNode = (id: string) => {
      present.delete(id);
      nodeList = nodeList.filter((n) => n.id !== id);
      edgeList = edgeList.filter((e) => e.source !== id && e.target !== id);
      setNodes(nodeList);
      setEdges(edgeList);
    };

    const addEdge = (edge: {
      id: string;
      source: string;
      target: string;
      relation?: string;
      label?: string;
    }) => {
      if (edgeList.some((e) => e.id === edge.id)) return;
      edgeList = [...edgeList, toFlowEdge(edge)];
      setEdges(edgeList);
    };

    const removeEdge = (id: string) => {
      edgeList = edgeList.filter((e) => e.id !== id);
      setEdges(edgeList);
    };

    const applyEvent = (event: DemoLog["events"][number]) => {
      setMode(event.mode);
      setElapsedSeconds(event.elapsed_seconds);
      const payload = event.payload as Record<string, unknown>;

      switch (event.event_type) {
        case "user_message_sent": {
          msgList = [
            ...msgList,
            {
              id: event.event_id,
              role: "user",
              text: String(payload.message ?? ""),
              attachedNodes: (payload.attached_nodes as DemoAttachedNode[]) ?? [],
            },
          ];
          setMessages(msgList);
          break;
        }
        case "assistant_response_received": {
          msgList = [
            ...msgList,
            {
              id: String(payload.message_id ?? event.event_id),
              role: "assistant",
              text: String(payload.text ?? ""),
              nodeCandidates:
                (payload.node_candidates as DemoChatEntry["nodeCandidates"]) ??
                [],
            },
          ];
          setMessages(msgList);
          break;
        }
        case "auto_action_triggered": {
          const fn = String(payload.function ?? "");
          msgList = [
            ...msgList,
            {
              id: String(payload.message_id ?? event.event_id),
              role: "assistant",
              text: String(payload.text ?? ""),
              nodeCandidates:
                (payload.node_candidates as DemoChatEntry["nodeCandidates"]) ??
                [],
              messageSubtype: fn === "challenger" ? "challenger" : "auto_action",
              autoActionFn: fn,
            },
          ];
          setMessages(msgList);
          break;
        }
        case "node_candidate_accepted": {
          const node = payload.node as {
            id: string;
            type: string;
            content: string;
          };
          const clientTempId = String(payload.clientTempId ?? "");
          if (clientTempId) {
            acceptedIds.add(clientTempId);
            setAcceptedCandidateIds(new Set(acceptedIds));
          }
          pushNode(node);
          // Recreate the relation edges this acceptance auto-draws.
          const candidate = candidateIndex.get(clientTempId);
          for (const rel of candidate?.suggestedRelations ?? []) {
            if (rel.targetNodeId === node.id) continue;
            if (!present.has(rel.targetNodeId)) continue;
            addEdge({
              id: `edge_${rel.targetNodeId}_${node.id}`,
              source: rel.targetNodeId,
              target: node.id,
              relation: rel.relation,
              label: rel.label,
            });
          }
          break;
        }
        case "node_candidate_dismissed": {
          const clientTempId = String(payload.clientTempId ?? "");
          if (clientTempId) {
            dismissedIds.add(clientTempId);
            setDismissedCandidateIds(new Set(dismissedIds));
          }
          break;
        }
        case "node_created": {
          pushNode(
            payload.node as { id: string; type: string; content: string },
          );
          break;
        }
        case "node_updated": {
          const node = payload.node as {
            id: string;
            content: string;
            type?: string;
          };
          nodeList = nodeList.map((n) =>
            n.id === node.id
              ? {
                  ...n,
                  type: node.type ?? n.type,
                  data: { ...(n.data as object), content: node.content },
                }
              : n,
          );
          setNodes(nodeList);
          break;
        }
        case "node_deleted": {
          removeNode((payload.node as { id: string }).id);
          break;
        }
        case "edge_created": {
          addEdge(
            payload.edge as {
              id: string;
              source: string;
              target: string;
              relation?: string;
              label?: string;
            },
          );
          break;
        }
        case "edge_deleted": {
          removeEdge((payload.edge as { id: string }).id);
          break;
        }
        case "session_finished": {
          // Snap to the exact final graph and reveal the summary.
          nodeList = finalFlowNodes;
          edgeList = finalFlowEdges;
          setNodes(nodeList);
          setEdges(edgeList);
          setSummary(
            (payload.summary as SessionSummaryData | undefined) ?? log.summary,
          );
          setIsFinished(true);
          break;
        }
        // session_started: no canvas/chat mutation.
        default:
          break;
      }
    };

    const scheduleNext = () => {
      if (cancelled || index >= log.events.length) return;
      const event = log.events[index];
      const prevElapsed =
        index > 0 ? log.events[index - 1].elapsed_seconds : 0;
      const gapMs = (event.elapsed_seconds - prevElapsed) * 1000 * SPEED;
      const delay =
        index === 0 ? FIRST_DELAY_MS : clamp(gapMs, MIN_DELAY_MS, MAX_DELAY_MS);

      const showsTyping =
        event.event_type === "assistant_response_received" ||
        event.event_type === "auto_action_triggered";
      if (showsTyping) setIsLoading(true);

      timer = setTimeout(() => {
        if (cancelled) return;
        applyEvent(event);
        setIsLoading(false);
        index += 1;
        scheduleNext();
      }, delay);
    };

    scheduleNext();

    return () => {
      cancelled = true;
      if (timer) clearTimeout(timer);
    };
    // runId forces a fresh replay; log identity is stable.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [log, runId]);

  return {
    nodes,
    edges,
    messages,
    mode,
    isLoading,
    isFinished,
    summary,
    elapsedSeconds,
    lastAddedNodeId,
    acceptedCandidateIds,
    dismissedCandidateIds,
    restart,
  };
}
