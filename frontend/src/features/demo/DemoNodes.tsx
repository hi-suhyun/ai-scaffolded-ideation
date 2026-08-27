import { Handle, Position, type NodeProps } from "@xyflow/react";
import {
  formatNodeDisplayLabel,
  type CanvasNodeData,
} from "../../context/WorkspaceContext";

// Read-only mirrors of IdeaNode / ClusterNode: same markup and styling, but no
// edit / attach / delete affordances since the demo plays back automatically.

export function DemoIdeaNode({ data, type }: NodeProps) {
  const d = data as CanvasNodeData;
  const nodeType = type ?? "idea";
  const nodeLabel = formatNodeDisplayLabel(String(nodeType), d.displayNumber);

  return (
    <div className={`idea-node idea-node--${nodeType}`}>
      <Handle type="target" position={Position.Left} />
      <div className="idea-node__type-label">{nodeLabel}</div>
      <div className="idea-node__content">{d.content}</div>
      <Handle type="source" position={Position.Right} />
    </div>
  );
}

export function DemoClusterNode({ data }: NodeProps) {
  const d = data as CanvasNodeData;
  const nodeLabel = formatNodeDisplayLabel("cluster", d.displayNumber);

  return (
    <div className="cluster-node">
      <Handle type="target" position={Position.Left} />
      <div className="cluster-node__label">{nodeLabel}</div>
      <div className="cluster-node__content">{d.content}</div>
      <Handle type="source" position={Position.Right} />
    </div>
  );
}
