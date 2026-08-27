import { useEffect } from "react";
import {
  Background,
  Controls,
  MiniMap,
  ReactFlow,
  useReactFlow,
  type Edge,
  type Node,
} from "@xyflow/react";
import "@xyflow/react/dist/style.css";
import { DemoIdeaNode, DemoClusterNode } from "./DemoNodes";

const nodeTypes = {
  idea: DemoIdeaNode,
  question: DemoIdeaNode,
  assumption: DemoIdeaNode,
  constraint: DemoIdeaNode,
  cluster: DemoClusterNode,
};

function AutoPanToNode({ lastAddedNodeId }: { lastAddedNodeId: string | null }) {
  const { getNode, setCenter } = useReactFlow();

  useEffect(() => {
    if (!lastAddedNodeId) return;
    const timer = setTimeout(() => {
      const node = getNode(lastAddedNodeId);
      if (node) {
        setCenter(node.position.x + 130, node.position.y + 80, {
          zoom: 0.9,
          duration: 500,
        });
      }
    }, 80);
    return () => clearTimeout(timer);
  }, [lastAddedNodeId, getNode, setCenter]);

  return null;
}

type Props = {
  nodes: Node[];
  edges: Edge[];
  lastAddedNodeId: string | null;
};

export function DemoCanvas({ nodes, edges, lastAddedNodeId }: Props) {
  return (
    <div className="canvas-wrapper">
      <ReactFlow
        nodes={nodes}
        edges={edges}
        nodeTypes={nodeTypes}
        nodesDraggable={false}
        nodesConnectable={false}
        elementsSelectable={false}
        zoomOnDoubleClick={false}
        deleteKeyCode={null}
        fitView
        fitViewOptions={{ padding: 0.3 }}
      >
        <Background gap={20} size={1} color="#E0DED6" />
        <Controls showInteractive={false} />
        <MiniMap nodeColor="#D3D1C7" maskColor="rgba(247,246,243,0.6)" />
        <AutoPanToNode lastAddedNodeId={lastAddedNodeId} />
      </ReactFlow>
    </div>
  );
}
