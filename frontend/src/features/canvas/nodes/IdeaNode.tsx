import { useEffect, useRef, useState } from "react";
import { Handle, Position, type NodeProps, useReactFlow } from "@xyflow/react";
import { useLanguage } from "../../../context/LanguageContext";
import {
  formatNodeDisplayLabel,
  useWorkspace,
  type CanvasNodeData,
} from "../../../context/WorkspaceContext";

export function IdeaNode({ id, data, type }: NodeProps) {
  const { deleteElements } = useReactFlow();
  const { t } = useLanguage();
  const {
    attachedNodeIds,
    editingNodeId,
    nodes,
    addChildNode,
    startEditingNode,
    stopEditingNode,
    toggleAttach,
    updateNodeContent,
    isFinished,
  } = useWorkspace();
  const d = data as CanvasNodeData;
  const isAttached = attachedNodeIds.includes(id);
  const isEditing = editingNodeId === id;
  const nodeType = type ?? "idea";
  const nodeNumber =
    d.displayNumber ?? Math.max(nodes.findIndex((node) => node.id === id) + 1, 1);
  const nodeLabel = formatNodeDisplayLabel(String(nodeType), nodeNumber);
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
    <div className={`idea-node idea-node--${nodeType} ${isAttached ? "idea-node--attached" : ""}`}>
      <Handle type="target" position={Position.Left} />
      {!isFinished && (
        <button
          className="idea-node__delete-btn nodrag"
          onClick={(e) => { e.stopPropagation(); void deleteElements({ nodes: [{ id }] }); }}
          title="Delete node"
        >
          ×
        </button>
      )}

      <div className="idea-node__type-label">{nodeLabel}</div>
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
        <div
          className="idea-node__content"
          onDoubleClick={(e) => {
            if (isFinished) return;
            e.stopPropagation();
            startEditingNode(id);
          }}
          title={isFinished ? undefined : t.canvas.editTitle}
        >
          {content}
        </div>
      )}

      {!isEditing && !isFinished && (
        <div className="idea-node__actions">
          <button
            className="idea-node__edit-btn"
            onClick={(e) => { e.stopPropagation(); startEditingNode(id); }}
            title="Edit node"
          >
            Edit
          </button>
          <button
            className={`idea-node__attach-btn ${isAttached ? "idea-node__attach-btn--active" : ""}`}
            onClick={(e) => { e.stopPropagation(); toggleAttach(id); }}
            title={isAttached ? "Remove from chat" : "Attach to chat"}
          >
            {isAttached ? "Attached" : "+ Chat"}
          </button>
          <button
            className="idea-node__child-btn"
            onClick={(e) => { e.stopPropagation(); addChildNode(id, t.canvas.newNode, "idea"); }}
            title={t.canvas.addChildTitle}
          >
            + New
          </button>
        </div>
      )}

      <Handle type="source" position={Position.Right} />
    </div>
  );
}
