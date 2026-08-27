import { useEffect, useRef, type ReactNode } from "react";
import { useLanguage } from "../../context/LanguageContext";
import type { LlmNodeCandidate, IdeationMode } from "../../types/api";
import type { DemoChatEntry } from "./types";

// Inline **bold** markdown → <strong>; everything else stays literal.
function renderInlineMarkdown(text: string): ReactNode[] {
  return text.split(/(\*\*.+?\*\*)/g).map((part, i) => {
    const bold = part.match(/^\*\*(.+?)\*\*$/);
    return bold ? <strong key={i}>{bold[1]}</strong> : part;
  });
}

function DemoCandidateCard({
  candidate,
  accepted,
  dismissed,
}: {
  candidate: LlmNodeCandidate;
  accepted: boolean;
  dismissed: boolean;
}) {
  const { t } = useLanguage();

  return (
    <div
      className={`candidate-card ${accepted ? "candidate-card--added" : ""} ${
        dismissed ? "candidate-card--dismissed" : ""
      }`}
    >
      <div className="candidate-card__header">
        <span className="candidate-card__type">{candidate.type}</span>
        <span className="candidate-card__title">{candidate.content}</span>
      </div>
      {candidate.rationale && (
        <div className="candidate-card__rationale">{candidate.rationale}</div>
      )}

      {accepted ? (
        <div className="candidate-card__added-label">✓ {t.candidate.added}</div>
      ) : dismissed ? (
        <div className="candidate-card__added-label candidate-card__dismissed-label">
          {t.candidate.dismiss}
        </div>
      ) : (
        // Buttons mirror the real card but are non-interactive — the replay
        // "clicks" them for you by emitting the accept/dismiss event.
        <div className="candidate-card__actions candidate-card__actions--demo">
          <span className="candidate-card__add-btn">{t.candidate.add}</span>
          <span className="candidate-card__dismiss-btn">{t.candidate.dismiss}</span>
        </div>
      )}
    </div>
  );
}

function DemoChatMessage({
  entry,
  acceptedCandidateIds,
  dismissedCandidateIds,
}: {
  entry: DemoChatEntry;
  acceptedCandidateIds: ReadonlySet<string>;
  dismissedCandidateIds: ReadonlySet<string>;
}) {
  const { t } = useLanguage();

  const subtypeClass = entry.messageSubtype
    ? `chat-msg--${entry.messageSubtype.replace("_", "-")}`
    : "";

  const autoLabel = entry.autoActionFn
    ? (t.autoAction as Record<string, string>)[entry.autoActionFn] ??
      entry.autoActionFn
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
            <DemoCandidateCard
              key={c.clientTempId}
              candidate={c}
              accepted={acceptedCandidateIds.has(c.clientTempId)}
              dismissed={dismissedCandidateIds.has(c.clientTempId)}
            />
          ))}
        </div>
      )}
    </div>
  );
}

type Props = {
  messages: DemoChatEntry[];
  isLoading: boolean;
  mode: IdeationMode;
  acceptedCandidateIds: ReadonlySet<string>;
  dismissedCandidateIds: ReadonlySet<string>;
};

export function DemoChatPanel({
  messages,
  isLoading,
  mode,
  acceptedCandidateIds,
  dismissedCandidateIds,
}: Props) {
  const { t } = useLanguage();
  const bottomRef = useRef<HTMLDivElement>(null);
  const modeIntro = t.modeIntro[mode];

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isLoading]);

  return (
    <div className="chat-panel">
      <div className={`chat-panel__mode-badge chat-panel__mode-badge--${mode}`}>
        {t.modeBadge[mode]}
      </div>

      <div className="chat-panel__history">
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
            <span className="mode-intro__features-label">
              {t.modeIntro.featuresLabel}
            </span>
            <div className="mode-intro__feature-list">
              {modeIntro.features.map((f) => (
                <span key={f.name} className="mode-intro__feature-chip" title={f.desc}>
                  {f.name}
                </span>
              ))}
            </div>
          </div>
        </div>

        {messages.map((entry) => (
          <DemoChatMessage
            key={entry.id}
            entry={entry}
            acceptedCandidateIds={acceptedCandidateIds}
            dismissedCandidateIds={dismissedCandidateIds}
          />
        ))}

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
    </div>
  );
}
