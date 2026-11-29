import { useEffect, useLayoutEffect, useRef } from 'react';

interface ShortcutProps {
  onRun: () => void;
  onStop: () => void;
  onFit: () => void;
}

export function useShortcuts({ onRun, onStop, onFit }: ShortcutProps) {
  const callbacks = useRef({ onRun, onStop, onFit });

  useLayoutEffect(() => {
    callbacks.current = { onRun, onStop, onFit };
  });

  useEffect(() => {
    const handler = (event: KeyboardEvent) => {
      const target = event.target as HTMLElement | null;
      const isFormTarget = ['INPUT', 'TEXTAREA', 'SELECT'].includes(target?.tagName ?? '');
      if (event.ctrlKey || event.metaKey || event.altKey || isFormTarget || target?.isContentEditable) return;
      if (event.key.toLowerCase() === 'r') callbacks.current.onRun();
      else if (event.key === 'Escape') callbacks.current.onStop();
      else if (event.key.toLowerCase() === 'f') callbacks.current.onFit();
    };
    window.addEventListener('keydown', handler);
    return () => window.removeEventListener('keydown', handler);
  }, []);
}
