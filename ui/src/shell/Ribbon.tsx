import { type WorkspaceId, workspaceDefinitions } from './workspaces';
interface RibbonProps {
  workspace: WorkspaceId;
  onCommand: (label: string, action?: 'run' | 'stop' | 'sweep-1d' | 'sweep-2d' | 'optimizer-start' | 'assistant-explain') => void;
}

export function Ribbon({ workspace, onCommand }: RibbonProps) {
  return (
    <section className="fu-ribbon" data-testid="ribbon">
      {workspaceDefinitions[workspace].groups.map((group) => (
        <div className="fu-ribbon-group" data-testid="ribbon-group" key={group.caption}>
          <span className="fu-ribbon-caption">{group.caption}</span>
          <div>
            {group.commands.map(({ label, icon: Icon, action }) => (
              <button type="button" key={label} onClick={() => onCommand(label, action)}>
                <Icon size={17} />
                <span>{label}</span>
              </button>
            ))}
          </div>
        </div>
      ))}
    </section>
  );
}
