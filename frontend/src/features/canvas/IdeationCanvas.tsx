import { useCallback, useEffect, useState } from "react";
import {
  Background,
  ConnectionLineType,
  Controls,
  MiniMap,
  ReactFlow,
  useReactFlow,
  type ReactFlowInstance,
} from "@xyflow/react";
import "@xyflow/react/dist/style.css";
import { useLanguage } from "../../context/LanguageContext";
import { useWorkspace } from "../../context/WorkspaceContext";
import { DeletableEdge } from "./edges/DeletableEdge";
import { IdeaNode } from "./nodes/IdeaNode";
import { ClusterNode } from "./nodes/ClusterNode";

function AutoPanToNode() {
  const { lastAddedNodeId } = useWorkspace();
  const { getNode, setCenter } = useReactFlow();

  useEffect(() => {
    if (!lastAddedNodeId) return;
    const timer = setTimeout(() => {
      const node = getNode(lastAddedNodeId);
      if (node) {
        setCenter(node.position.x + 130, node.position.y + 80, { zoom: 1, duration: 450 });
      }
    }, 60);
    return () => clearTimeout(timer);
  }, [lastAddedNodeId, getNode, setCenter]);

  return null;
}

const nodeTypes = {
  idea: IdeaNode,
  question: IdeaNode,
  assumption: IdeaNode,
  constraint: IdeaNode,
  cluster: ClusterNode,
};

const edgeTypes = {
  deletable: DeletableEdge,
};

export function IdeationCanvas() {
  const [flowInstance, setFlowInstance] = useState<ReactFlowInstance | null>(null);
  const {
    nodes,
    edges,
    onNodesChange,
    onEdgesChange,
    onConnect,
    onEdgeReconnect,
    addNodeDirectly,
    isFinished,
  } = useWorkspace();
  const { t } = useLanguage();

  const onPaneClick = useCallback(
    (event: React.MouseEvent) => {
      if (isFinished || event.detail !== 2) return;
      const position = flowInstance?.screenToFlowPosition({
        x: event.clientX,
        y: event.clientY,
      });
      addNodeDirectly(t.canvas.newNode, "idea", position);
    },
    [addNodeDirectly, flowInstance, t.canvas.newNode, isFinished],
  );

  const emptyLines = t.canvas.emptyDesc.split("\n");

  return (
    <div className="canvas-wrapper">
      <ReactFlow
        nodes={nodes}
        edges={edges}
        onNodesChange={onNodesChange}
        onEdgesChange={onEdgesChange}
        onConnect={isFinished ? undefined : onConnect}
        onReconnect={isFinished ? undefined : onEdgeReconnect}
        nodesDraggable={!isFinished}
        nodesConnectable={!isFinished}
        nodeTypes={nodeTypes}
        edgeTypes={edgeTypes}
        onInit={setFlowInstance}
        onPaneClick={onPaneClick}
        zoomOnDoubleClick={false}
        deleteKeyCode={isFinished ? null : "Delete"}
        fitView
        fitViewOptions={{ padding: 0.3 }}
        defaultEdgeOptions={{
          type: "deletable",
          reconnectable: true,
          markerEnd: { type: "arrowclosed", color: "#B8B6AE", width: 16, height: 16 },
          style: { strokeWidth: 1.5, stroke: "#B8B6AE" },
        }}
        connectionLineType={ConnectionLineType.SmoothStep}
        connectionLineStyle={{ strokeWidth: 1.5, stroke: "#B8B6AE" }}
      >
        <Background gap={20} size={1} color="#E0DED6" />
        <Controls />
        <MiniMap nodeColor="#D3D1C7" maskColor="rgba(247,246,243,0.6)" />
        <AutoPanToNode />
      </ReactFlow>

      {nodes.length === 0 && (
        <div className="canvas-empty">
          <div className="canvas-empty__icon">✦</div>
          <div className="canvas-empty__title">{t.canvas.emptyTitle}</div>
          <div className="canvas-empty__desc">
            {emptyLines.map((line, i) => (
              <span key={i}>{line}{i < emptyLines.length - 1 && <br />}</span>
            ))}
          </div>
        </div>
      )}

      <div className="canvas-hint">{t.canvas.hint}</div>
    </div>
  );
}
