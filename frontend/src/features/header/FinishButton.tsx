import { useState } from "react";
import { useLanguage } from "../../context/LanguageContext";
import { useWorkspace } from "../../context/WorkspaceContext";

export function FinishButton() {
  const { finishCurrentSession, isFinished } = useWorkspace();
  const { t } = useLanguage();
  const [confirming, setConfirming] = useState(false);
  const [loading, setLoading] = useState(false);

  if (isFinished) {
    return <div className="finish-btn finish-btn--done">{t.header.finishDone}</div>;
  }

  if (confirming) {
    return (
      <div className="finish-confirm">
        <span className="finish-confirm__label">{t.header.finishConfirmLabel}</span>
        <button
          className="finish-btn finish-btn--yes"
          disabled={loading}
          onClick={async () => {
            setLoading(true);
            await finishCurrentSession();
            setLoading(false);
            setConfirming(false);
          }}
        >
          {loading ? "···" : t.header.finishConfirmYes}
        </button>
        <button
          className="finish-btn finish-btn--cancel"
          onClick={() => setConfirming(false)}
        >
          {t.header.finishConfirmCancel}
        </button>
      </div>
    );
  }

  return (
    <button className="finish-btn" onClick={() => setConfirming(true)}>
      {t.header.finish}
    </button>
  );
}
