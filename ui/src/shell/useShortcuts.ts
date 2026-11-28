import { useEffect } from 'react';

interface ShortcutProps {
  onRun: () => void;
  onStop: () => void;
  onFit: () => void;
}

export function useShortcuts({ onRun, onStop, onFit }: ShortcutProps) {
  useEffect(() => {
    const handler = (event: KeyboardEvent) => {
      const target = event.target as HTMLElement | null;
      const isFormTarget = ['INPUT', 'TEXTAREA', 'SELECT'].includes(target?.tagName ?? '');
      if (event.ctrlKey || event.metaKey || event.altKey || isFormTarget || target?.isContentEditable) return;
      if (event.key.toLowerCase() === 'r') onRun();
      else if (event.key === 'Escape') onStop();
      else if (event.key.toLowerCase() === 'f') onFit();
    };
    window.addEventListener('keydown', handler);
    return () => window.removeEventListener('keydown', handler);
  }, [onFit, onRun, onStop]);
}
