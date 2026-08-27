import { useState } from "react";
import { LanguageProvider } from "./context/LanguageContext";
import { WorkspaceProvider } from "./context/WorkspaceContext";
import { DemoWorkspace } from "./features/demo/DemoWorkspace";
import { IdeationWorkspace } from "./features/ideation/IdeationWorkspace";
import { SetupScreen } from "./features/setup/SetupScreen";
import type { SessionCondition } from "./types/api";

type View =
  | { kind: "setup" }
  | { kind: "session"; condition: SessionCondition }
  | { kind: "demo" };

export function App() {
  return (
    <LanguageProvider>
      <AppContent />
    </LanguageProvider>
  );
}

function AppContent() {
  const [view, setView] = useState<View>({ kind: "setup" });

  if (view.kind === "demo") {
    return <DemoWorkspace onExit={() => setView({ kind: "setup" })} />;
  }

  if (view.kind === "session") {
    return (
      <WorkspaceProvider condition={view.condition}>
        <IdeationWorkspace />
      </WorkspaceProvider>
    );
  }

  return (
    <SetupScreen
      onStart={(condition) => setView({ kind: "session", condition })}
      onDemo={() => setView({ kind: "demo" })}
    />
  );
}
