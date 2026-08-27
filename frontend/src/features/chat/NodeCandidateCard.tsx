import { useState } from "react";
import { useLanguage } from "../../context/LanguageContext";
import { useWorkspace } from "../../context/WorkspaceContext";
import type { LlmNodeCandidate } from "../../types/api";

type Props = {
  candidate: LlmNodeCandidate;
  parentNodeIds?: string[];
  onAdded?: () => void;
};

export function NodeCandidateCard({ candidate, parentNodeIds, onAdded }: Props) {
  const { addCandidateToCanvas, dismissCandidate, isFinished } = useWorkspace();
  const { t } = useLanguage();
  const [added, setAdded] = useState(false);
  const [dismissed, setDismissed] = useState(false);

  if (dismissed) return null;

  return (
    <div className={`candidate-card ${added ? "candidate-card--added" : ""}`}>
      <div className="candidate-card__header">
        <span className="candidate-card__type">{candidate.type}</span>
        <span className="candidate-card__title">{candidate.content}</span>
      </div>

      {candidate.rationale && (
        <div className="candidate-card__rationale">{candidate.rationale}</div>
      )}

      {isFinished ? null : !added ? (
        <div className="candidate-card__actions">
          <button
            className="candidate-card__add-btn"
            onClick={() => {
              addCandidateToCanvas(candidate, parentNodeIds);
              setAdded(true);
              onAdded?.();
            }}
          >
            {t.candidate.add}
          </button>
          <button
            className="candidate-card__dismiss-btn"
            onClick={() => {
              dismissCandidate(candidate);
              setDismissed(true);
            }}
          >
            {t.candidate.dismiss}
          </button>
        </div>
      ) : (
        <div className="candidate-card__added-label">{t.candidate.added}</div>
      )}
    </div>
  );
}
