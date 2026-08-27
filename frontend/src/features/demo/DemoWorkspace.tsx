import { useState } from "react";
import { useLanguage } from "../../context/LanguageContext";
import type { SessionSummaryData } from "../../types/api";
import { DemoCanvas } from "./DemoCanvas";
import { DemoChatPanel } from "./DemoChat";
import demoSession from "./demoSession.json";
import type { DemoLog } from "./types";
import { useDemoReplay } from "./useDemoReplay";

const log = demoSession as unknown as DemoLog;

const CHAT_WIDTH = 440;

const COPY = {
  ko: {
    badge: "데모 자동 재생",
    diverge: "Diverge",
    converge: "Converge",
    exit: "← 나가기",
    restartTitle: "데모 세션 완료",
    restart: "↻ 다시 재생",
    close: "닫고 내용 보기",
    reopen: "요약 다시 보기",
    note: "실제 유저테스트 세션을 그대로 재생한 데모예요. 입력·편집은 할 수 없어요.",
    flow: "아이디에이션 흐름",
    openQuestions: "열린 질문",
    nextSteps: "다음 단계",
  },
  en: {
    badge: "DEMO AUTOPLAY",
    diverge: "Diverge",
    converge: "Converge",
    exit: "← Exit",
    restartTitle: "Demo session complete",
    restart: "↻ Replay",
    close: "Close and review",
    reopen: "Show summary",
    note: "A replay of a real user-test session. Input and editing are disabled.",
    flow: "Ideation flow",
    openQuestions: "Open questions",
    nextSteps: "Next steps",
  },
} as const;

function formatTime(seconds: number): string {
  const m = Math.floor(seconds / 60).toString().padStart(2, "0");
  const s = (seconds % 60).toString().padStart(2, "0");
  return `${m}:${s}`;
}

function DemoSummary({
  summary,
  copy,
  onRestart,
}: {
  summary: SessionSummaryData;
  copy: (typeof COPY)[keyof typeof COPY];
  onRestart: () => void;
}) {
  const [open, setOpen] = useState(true);

  if (!open) {
    return (
      <div className="summary-reopen-bar">
        <span className="summary-reopen-bar__note">{copy.note}</span>
        <button type="button" className="summary-reopen" onClick={() => setOpen(true)}>
          ↑ {copy.reopen}
        </button>
      </div>
    );
  }

  return (
    <div className="summary-overlay">
      <div className="summary-modal">
        <button
          type="button"
          className="summary-modal__close"
          onClick={() => setOpen(false)}
          aria-label={copy.close}
          title={copy.close}
        >
          ×
        </button>
        <div className="summary-modal__tag">{copy.restartTitle}</div>
        <h2 className="summary-modal__title">{summary.title}</h2>

        <div className="summary-sections">
          <section className="summary-section">
            <div className="summary-section__label">{copy.flow}</div>
            <ol className="summary-list">
              {summary.flow.map((step, i) => (
                <li key={i}>{step}</li>
              ))}
            </ol>
          </section>
          <section className="summary-section">
            <div className="summary-section__label">{copy.openQuestions}</div>
            <ul className="summary-list">
              {summary.open_questions.map((q, i) => (
                <li key={i}>{q}</li>
              ))}
            </ul>
          </section>
          <section className="summary-section">
            <div className="summary-section__label">{copy.nextSteps}</div>
            <ul className="summary-list">
              {summary.next_steps.map((s, i) => (
                <li key={i}>{s}</li>
              ))}
            </ul>
          </section>
        </div>

        <div className="summary-download">
          <div className="summary-actions">
            <button type="button" className="summary-download__btn" onClick={onRestart}>
              {copy.restart}
            </button>
            <button
              type="button"
              className="summary-review__btn"
              onClick={() => setOpen(false)}
            >
              {copy.close}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

export function DemoWorkspace({ onExit }: { onExit: () => void }) {
  const { lang } = useLanguage();
  const copy = COPY[lang];
  const {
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
  } = useDemoReplay(log);

  return (
    <div className="workspace">
      <header className="app-header">
        <div className="app-header__left">
          <span className="app-header__brand">Ideation</span>
          <span className="demo-badge">{copy.badge}</span>
          <div className="mode-toggle mode-toggle--readonly">
            <span
              className={`mode-toggle__btn ${
                mode === "diverge" ? "mode-toggle__btn--active" : ""
              }`}
            >
              {copy.diverge}
            </span>
            <span
              className={`mode-toggle__btn ${
                mode === "converge" ? "mode-toggle__btn--active" : ""
              }`}
            >
              {copy.converge}
            </span>
          </div>
        </div>
        <div className="app-header__right">
          <div className="session-timer">{formatTime(elapsedSeconds)}</div>
          <button type="button" className="demo-exit-btn" onClick={onExit}>
            {copy.exit}
          </button>
        </div>
      </header>

      <div className="workspace__body">
        <div className="chat-panel-sizer" style={{ width: CHAT_WIDTH }}>
          <DemoChatPanel
            messages={messages}
            isLoading={isLoading}
            mode={mode}
            acceptedCandidateIds={acceptedCandidateIds}
            dismissedCandidateIds={dismissedCandidateIds}
          />
        </div>
        <div className="resize-handle resize-handle--static" />
        <div className="canvas-sizer">
          <DemoCanvas nodes={nodes} edges={edges} lastAddedNodeId={lastAddedNodeId} />
        </div>
      </div>

      {isFinished && summary && (
        <DemoSummary summary={summary} copy={copy} onRestart={restart} />
      )}
    </div>
  );
}
