import { useEffect, useState } from "react";
import { useWorkspace } from "../../context/WorkspaceContext";

function format(seconds: number): string {
  const m = Math.floor(seconds / 60).toString().padStart(2, "0");
  const s = (seconds % 60).toString().padStart(2, "0");
  return `${m}:${s}`;
}

export function SessionTimer() {
  const { startTime, isFinished } = useWorkspace();
  const [elapsed, setElapsed] = useState(0);

  useEffect(() => {
    if (isFinished) return;
    const id = setInterval(() => {
      setElapsed(Math.floor((Date.now() - startTime) / 1000));
    }, 1000);
    return () => clearInterval(id);
  }, [startTime, isFinished]);

  return (
    <div className="session-timer" title="경과 시간">
      {format(elapsed)}
    </div>
  );
}
