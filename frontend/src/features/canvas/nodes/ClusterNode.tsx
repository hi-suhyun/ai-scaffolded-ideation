import { useEffect, useRef, useState } from "react";
import { Handle, Position, type NodeProps } from "@xyflow/react";
import {
  formatNodeDisplayLabel,
  useWorkspace,
  type CanvasNodeData,
} from "../../../context/WorkspaceContext";

export function ClusterNode({ id, data }: NodeProps) {
  const { editingNodeId, nodes, startEditingNode, stopEditingNode, updateNodeContent } =
    useWorkspace();
  const d = data as CanvasNodeData;
  const isEditing = editingNodeId === id;
  const nodeNumber =
    d.displayNumber ?? Math.max(nodes.findIndex((node) => node.id === id) + 1, 1);
  const nodeLabel = formatNodeDisplayLabel("cluster", nodeNumber);
  const content = d.content;
  const [draft, setDraft] = useState(content);
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  useEffect(() => {
    if (!isEditing) return;
    setDraft(content);

    const focusAndSelect = () => {
      const textarea = textareaRef.current;
      if (!textarea) return;
      textarea.focus({ preventScroll: true });
      textarea.select();
    };

    let timeoutId: number | undefined;
    const frame = requestAnimationFrame(() => {
      focusAndSelect();
      timeoutId = window.setTimeout(focusAndSelect, 0);
    });

    return () => {
      cancelAnimationFrame(frame);
      if (timeoutId !== undefined) window.clearTimeout(timeoutId);
    };
  }, [content, isEditing]);

  function commitDraft() {
    if (draft.trim()) {
      updateNodeContent(id, draft);
      return;
    }

    setDraft(content);
    stopEditingNode();
  }

  return (
    <div className="cluster-node">
      <Handle type="target" position={Position.Left} />

      <div className="cluster-node__label">{nodeLabel}</div>
      {isEditing ? (
        <div
          className="idea-node__edit nodrag nowheel"
          onClick={(event) => event.stopPropagation()}
          onDoubleClick={(event) => event.stopPropagation()}
          onKeyDown={(event) => {
            if (event.key === "Escape") {
              event.preventDefault();
              textareaRef.current?.blur();
            }
          }}
        >
          <textarea
            ref={textareaRef}
            className="idea-node__edit-body"
            value={draft}
            onChange={(event) => setDraft(event.target.value)}
            onBlur={commitDraft}
            rows={3}
            maxLength={2000}
          />
        </div>
      ) : (
        <>
          <div className="cluster-node__content">{content}</div>
          <div className="idea-node__actions">
            <button
              className="idea-node__edit-btn"
              onClick={(e) => { e.stopPropagation(); startEditingNode(id); }}
              title="Edit node"
            >
              Edit
            </button>
          </div>
        </>
      )}

      <Handle type="source" position={Position.Right} />
    </div>
  );
}
