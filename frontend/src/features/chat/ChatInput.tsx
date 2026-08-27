import { useRef, useState } from "react";
import { useLanguage } from "../../context/LanguageContext";
import { getNodeDisplayLabel, useWorkspace } from "../../context/WorkspaceContext";

export function ChatInput() {
  const [text, setText] = useState("");
  const { sendUserMessage, isLoading, isFinished, attachedNodeIds, nodes, toggleAttach } =
    useWorkspace();
  const { t } = useLanguage();
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  const attachedNodes = nodes.filter((n) => attachedNodeIds.includes(n.id));
  const canSend = (text.trim().length > 0 || attachedNodes.length > 0) && !isFinished;

  async function submit() {
    const trimmed = text.trim();
    if (!canSend || isLoading || isFinished) return;
    setText("");
    await sendUserMessage(trimmed);
    textareaRef.current?.focus();
  }

  function handleKeyDown(e: React.KeyboardEvent<HTMLTextAreaElement>) {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      void submit();
    }
  }

  return (
    <form
      className="chat-input"
      onSubmit={(e) => { e.preventDefault(); void submit(); }}
    >
      {attachedNodes.length > 0 && (
        <div className="chat-input__attachments">
          {attachedNodes.map((n) => (
            <span key={n.id} className="attach-chip">
              <span className="attach-chip__label">
                {getNodeDisplayLabel(n)}
              </span>
              <button
                type="button"
                className="attach-chip__remove"
                onClick={() => toggleAttach(n.id)}
                aria-label="Remove attachment"
              >
                ×
              </button>
            </span>
          ))}
        </div>
      )}

      <div className="chat-input__row">
        <textarea
          ref={textareaRef}
          className="chat-input__textarea"
          placeholder={attachedNodes.length > 0 ? t.chat.placeholderWithNode : t.chat.placeholder}
          value={text}
          onChange={(e) => setText(e.target.value)}
          onKeyDown={handleKeyDown}
          rows={3}
          disabled={isLoading || isFinished}
        />
        <button
          type="submit"
          className="chat-input__send"
          disabled={isLoading || !canSend || isFinished}
        >
          {isLoading ? "···" : t.chat.send}
        </button>
      </div>
      <div className="chat-input__hint">{t.chat.hint}</div>
    </form>
  );
}
