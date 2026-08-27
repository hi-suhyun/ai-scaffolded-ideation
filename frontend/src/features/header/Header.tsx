import { useWorkspace } from "../../context/WorkspaceContext";
import { ModeToggle } from "./ModeToggle";
import { SessionTimer } from "./SessionTimer";
import { FinishButton } from "./FinishButton";

export function Header() {
  const { condition } = useWorkspace();

  return (
    <header className="app-header">
      <div className="app-header__left">
        <span className="app-header__brand">Ideation</span>
        {condition === "experimental" && <ModeToggle />}
      </div>
      <div className="app-header__right">
        <SessionTimer />
        <FinishButton />
      </div>
    </header>
  );
}
