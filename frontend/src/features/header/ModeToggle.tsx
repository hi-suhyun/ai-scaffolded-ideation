import { useWorkspace } from "../../context/WorkspaceContext";
import type { IdeationMode } from "../../types/api";

export function ModeToggle() {
  const { mode, setMode, isFinished } = useWorkspace();

  function select(next: IdeationMode) {
    if (isFinished) return;
    if (next !== mode) setMode(next);
  }

  return (
    <div className="mode-toggle">
      <button
        className={`mode-toggle__btn ${mode === "diverge" ? "mode-toggle__btn--active" : ""}`}
        onClick={() => select("diverge")}
        disabled={isFinished}
      >
        Diverge
      </button>
      <button
        className={`mode-toggle__btn ${mode === "converge" ? "mode-toggle__btn--active" : ""}`}
        onClick={() => select("converge")}
        disabled={isFinished}
      >
        Converge
      </button>
    </div>
  );
}
