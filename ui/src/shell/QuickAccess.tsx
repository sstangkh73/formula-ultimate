import { Redo, Save, Undo } from 'lucide-react';
const actions = [
  { label: 'Save', icon: Save },
  { label: 'Undo', icon: Undo },
  { label: 'Redo', icon: Redo },
];

export function QuickAccess() {
  return (
    <div className="fu-quick-access" data-testid="quick-access">
      {actions.map(({ label, icon: Icon }) => (
        <button key={label} type="button" aria-label={label} title={label} disabled>
          <Icon size={16} />
        </button>
      ))}
    </div>
  );
}
