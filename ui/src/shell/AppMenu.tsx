import { ChevronDown, File } from 'lucide-react';
import { useEffect, useRef, useState } from 'react';

interface AppMenuProps {
  onCommand: (label: string) => void;
}

export function AppMenu({ onCommand }: AppMenuProps) {
  const [open, setOpen] = useState(false);
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const close = (event: MouseEvent) => {
      if (!ref.current?.contains(event.target as Node)) {
        setOpen(false);
      }
    };
    const escape = (event: KeyboardEvent) => {
      if (event.key === 'Escape') {
        setOpen(false);
      }
    };
    document.addEventListener('mousedown', close);
    document.addEventListener('keydown', escape);
    return () => {
      document.removeEventListener('mousedown', close);
      document.removeEventListener('keydown', escape);
    };
  }, []);

  const menuItems = ['New study', 'Open setup', 'Save setup', 'Export run'];

  return (
    <div className="fu-menu" data-testid="app-menu" ref={ref}>
      <button type="button" onClick={() => setOpen((value) => !value)}>
        File
        <ChevronDown size={14} />
      </button>
      {open && (
        <div role="menu" className="fu-menu-popover">
          {menuItems.map((label) => (
            <button
              key={label}
              role="menuitem"
              type="button"
              onClick={() => {
                onCommand(label);
                setOpen(false);
              }}
            >
              <File size={14} />
              {label}
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
