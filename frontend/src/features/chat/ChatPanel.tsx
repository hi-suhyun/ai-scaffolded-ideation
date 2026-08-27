import { useEffect, useRef } from "react";
import { useLanguage } from "../../context/LanguageContext";
import { useWorkspace } from "../../context/WorkspaceContext";
import { ChatMessage } from "./ChatMessage";
import { ChatInput } from "./ChatInput";

export function ChatPanel() {
  const { messages, isLoading, mode, condition } = useWorkspace();
  const { t } = useLanguage();
  const bottomRef = useRef<HTMLDivElement>(null);

  const isBaseline = condition === "baseline";
  const modeIntro = t.modeIntro[mode];

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  return (
    <div className="chat-panel">
      <div
        className={`chat-panel__mode-badge chat-panel__mode-badge--${
          isBaseline ? "baseline" : mode
        }`}
      >
        {isBaseline ? t.modeBadge.baseline : t.modeBadge[mode]}
      </div>

      <div className="chat-panel__history">
        {!isBaseline && (
          <div className={`mode-intro mode-intro--${mode}`}>
            <div className="mode-intro__header">
              <span className="mode-intro__icon">{mode === "diverge" ? "✦" : "◈"}</span>
              <span className="mode-intro__label">{modeIntro.label}</span>
            </div>
            <p className="mode-intro__summary">{modeIntro.summary}</p>
            <ul className="mode-intro__tips">
              {modeIntro.tips.map((tip) => (
                <li key={tip}>{tip}</li>
              ))}
            </ul>
            <div className="mode-intro__features">
              <span className="mode-intro__features-label">{t.modeIntro.featuresLabel}</span>
              <div className="mode-intro__feature-list">
                {modeIntro.features.map((f) => (
                  <span key={f.name} className="mode-intro__feature-chip" title={f.desc}>
                    {f.name}
                  </span>
                ))}
              </div>
            </div>
          </div>
        )}

        {messages.length > 0 &&
          messages.map((entry) => <ChatMessage key={entry.id} entry={entry} />)}

        {isLoading && (
          <div className="chat-msg chat-msg--assistant">
            <div className="chat-msg__text chat-msg__text--loading">
              <span className="loading-dot" />
              <span className="loading-dot" />
              <span className="loading-dot" />
            </div>
          </div>
        )}

        <div ref={bottomRef} />
      </div>

      <ChatInput />
    </div>
  );
}
