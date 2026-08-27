import type { ReactNode } from "react";
import { useLanguage } from "../../context/LanguageContext";
import { useWorkspace } from "../../context/WorkspaceContext";
import type { ChatEntry } from "../../context/WorkspaceContext";
import { NodeCandidateCard } from "./NodeCandidateCard";

type Props = {
  entry: ChatEntry;
};

// Render inline **bold** markdown as <strong>; everything else stays literal
// (newlines are preserved by the container's `white-space: pre-wrap`).
function renderInlineMarkdown(text: string): ReactNode[] {
  return text.split(/(\*\*.+?\*\*)/g).map((part, i) => {
    const bold = part.match(/^\*\*(.+?)\*\*$/);
    return bold ? <strong key={i}>{bold[1]}</strong> : part;
  });
}

export function ChatMessage({ entry }: Props) {
  const { confirmModeSwitch, dismissModeSuggestion } = useWorkspace();
  const { t } = useLanguage();

  const subtypeClass = entry.messageSubtype
    ? `chat-msg--${entry.messageSubtype.replace("_", "-")}`
    : "";

  const autoLabel = entry.autoActionFn
    ? (t.autoAction as Record<string, string>)[entry.autoActionFn] ?? entry.autoActionFn
    : null;

  return (
    <div className={`chat-msg chat-msg--${entry.role} ${subtypeClass}`}>
      {entry.messageSubtype === "challenger" && (
        <div className="chat-msg__subtype-badge chat-msg__subtype-badge--challenger">
          {t.autoAction.challenger}
        </div>
      )}
      {entry.messageSubtype === "auto_action" && autoLabel && (
        <div className="chat-msg__subtype-badge chat-msg__subtype-badge--auto">
          {autoLabel}
        </div>
      )}
      {entry.messageSubtype === "mode_switch" && (
        <div className="chat-msg__subtype-badge chat-msg__subtype-badge--mode">
          {t.autoAction.modeSuggestion}
        </div>
      )}

      {entry.attachedNodes && entry.attachedNodes.length > 0 && (
        <div className="chat-msg__attachments">
          {entry.attachedNodes.map((n) => (
            <span key={n.id} className="attach-chip attach-chip--sent">
              {n.label}
            </span>
          ))}
        </div>
      )}

      {entry.text.trim() && (
        <div className="chat-msg__text">{renderInlineMarkdown(entry.text)}</div>
      )}

      {entry.nodeCandidates && entry.nodeCandidates.length > 0 && (
        <div className="chat-msg__candidates">
          {entry.nodeCandidates.map((c) => (
            <NodeCandidateCard
              key={c.clientTempId}
              candidate={c}
              parentNodeIds={entry.sourceAttachedNodeIds}
            />
          ))}
        </div>
      )}

      {entry.pendingSuggestedMode && (
        <div className="chat-msg__mode-switch">
          <button
            className="mode-switch-btn mode-switch-btn--confirm"
            onClick={() => confirmModeSwitch(entry.pendingSuggestedMode!)}
          >
            {entry.pendingSuggestedMode === "converge"
              ? t.modeSwitch.toConverge
              : t.modeSwitch.toDiverge}
          </button>
          <button
            className="mode-switch-btn mode-switch-btn--dismiss"
            onClick={() => dismissModeSuggestion(entry.id)}
          >
            {t.modeSwitch.keepGoing}
          </button>
        </div>
      )}
    </div>
  );
}
