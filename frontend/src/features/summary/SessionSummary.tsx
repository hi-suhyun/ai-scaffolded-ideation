import { useLanguage } from "../../context/LanguageContext";
import { useWorkspace } from "../../context/WorkspaceContext";

export function SessionSummary() {
  const { summary, isFinished, summaryOpen, openSummary, closeSummary, downloadSessionLog } =
    useWorkspace();
  const { t } = useLanguage();

  if (!isFinished || !summary) return null;

  // Minimized: modal hidden so the user can review the read-only chat/canvas.
  if (!summaryOpen) {
    return (
      <div className="summary-reopen-bar">
        <span className="summary-reopen-bar__note">{t.summary.readonlyNote}</span>
        <button type="button" className="summary-reopen" onClick={openSummary}>
          ↑ {t.summary.reopen}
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
          onClick={closeSummary}
          aria-label={t.summary.close}
          title={t.summary.close}
        >
          ×
        </button>
        <div className="summary-modal__tag">{t.summary.tag}</div>
        <h2 className="summary-modal__title">{summary.title}</h2>

        <div className="summary-sections">
          <section className="summary-section">
            <div className="summary-section__label">{t.summary.flow}</div>
            <ol className="summary-list">
              {summary.flow.map((step, i) => (
                <li key={i}>{step}</li>
              ))}
            </ol>
          </section>

          <section className="summary-section">
            <div className="summary-section__label">{t.summary.openQuestions}</div>
            <ul className="summary-list">
              {summary.open_questions.map((q, i) => (
                <li key={i}>{q}</li>
              ))}
            </ul>
          </section>

          <section className="summary-section">
            <div className="summary-section__label">{t.summary.nextSteps}</div>
            <ul className="summary-list">
              {summary.next_steps.map((s, i) => (
                <li key={i}>{s}</li>
              ))}
            </ul>
          </section>
        </div>

        <div className="summary-download">
          <p className="summary-download__hint">{t.summary.downloadHint}</p>
          <div className="summary-actions">
            <button
              type="button"
              className="summary-download__btn"
              onClick={downloadSessionLog}
            >
              ↓ {t.summary.download}
            </button>
            <button
              type="button"
              className="summary-review__btn"
              onClick={closeSummary}
            >
              {t.summary.close}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
