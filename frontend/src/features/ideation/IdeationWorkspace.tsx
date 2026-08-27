import { useCallback, useEffect, useRef, useState } from "react";
import { Header } from "../header/Header";
import { ChatPanel } from "../chat/ChatPanel";
import { IdeationCanvas } from "../canvas/IdeationCanvas";
import { SessionSummary } from "../summary/SessionSummary";

const MIN_W = 280;
const MAX_W = 700;
const DEFAULT_W = 440;

export function IdeationWorkspace() {
  const [chatWidth, setChatWidth] = useState(DEFAULT_W);
  const dragging = useRef(false);
  const startX = useRef(0);
  const startW = useRef(0);

  const onDividerMouseDown = useCallback(
    (e: React.MouseEvent) => {
      e.preventDefault();
      dragging.current = true;
      startX.current = e.clientX;
      startW.current = chatWidth;
      document.body.style.cursor = "col-resize";
      document.body.style.userSelect = "none";
    },
    [chatWidth],
  );

  useEffect(() => {
    const onMouseMove = (e: MouseEvent) => {
      if (!dragging.current) return;
      const next = Math.min(
        MAX_W,
        Math.max(MIN_W, startW.current + e.clientX - startX.current),
      );
      setChatWidth(next);
    };
    const onMouseUp = () => {
      if (!dragging.current) return;
      dragging.current = false;
      document.body.style.cursor = "";
      document.body.style.userSelect = "";
    };
    document.addEventListener("mousemove", onMouseMove);
    document.addEventListener("mouseup", onMouseUp);
    return () => {
      document.removeEventListener("mousemove", onMouseMove);
      document.removeEventListener("mouseup", onMouseUp);
    };
  }, []);

  return (
    <div className="workspace">
      <Header />
      <div className="workspace__body">
        <div className="chat-panel-sizer" style={{ width: chatWidth }}>
          <ChatPanel />
        </div>
        <div className="resize-handle" onMouseDown={onDividerMouseDown} />
        <div className="canvas-sizer">
          <IdeationCanvas />
        </div>
      </div>
      <SessionSummary />
    </div>
  );
}
