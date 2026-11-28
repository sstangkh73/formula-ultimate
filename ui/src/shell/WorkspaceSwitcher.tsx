import { workspaceDefinitions, type WorkspaceId } from './workspaces';
interface WorkspaceSwitcherProps {
  active: WorkspaceId;
  onChange: (id: WorkspaceId) => void;
}

export function WorkspaceSwitcher({ active, onChange }: WorkspaceSwitcherProps) {
  const workspaceIds = Object.keys(workspaceDefinitions) as WorkspaceId[];

  return (
    <nav className="fu-workspace-switcher" data-testid="workspace-switcher">
      {workspaceIds.map((id) => (
        <button
          key={id}
          type="button"
          data-testid={`workspace-${id}`}
          aria-pressed={active === id}
          onClick={() => onChange(id)}
        >
          {workspaceDefinitions[id].label}
        </button>
      ))}
    </nav>
  );
}
