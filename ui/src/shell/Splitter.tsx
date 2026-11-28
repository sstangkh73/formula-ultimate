import { useRef } from 'react';

interface SplitterProps {
  orientation: 'vertical' | 'horizontal';
  size: number;
  min: number;
  max: number;
  onResize: (size: number) => void;
  label: string;
}

export function Splitter({ orientation, size, min, max, onResize, label }: SplitterProps) {
  const start = useRef({ pointer: 0, size });
  const update = (value: number) => onResize(Math.max(min, Math.min(max, value)));

  return <div
    className={`fu-splitter fu-splitter-${orientation}`}
    role="separator"
    aria-orientation={orientation}
    aria-label={label}
    tabIndex={0}
    data-size={size}
    onPointerDown={(event) => {
      start.current = { pointer: orientation === 'vertical' ? event.clientX : event.clientY, size };
      event.currentTarget.setPointerCapture(event.pointerId);
    }}
    onPointerMove={(event) => {
      if (!event.currentTarget.hasPointerCapture(event.pointerId)) return;
      const pointer = orientation === 'vertical' ? event.clientX : event.clientY;
      update(start.current.size + pointer - start.current.pointer);
    }}
    onKeyDown={(event) => {
      const increaseKey = orientation === 'vertical' ? 'ArrowRight' : 'ArrowDown';
      const decreaseKey = orientation === 'vertical' ? 'ArrowLeft' : 'ArrowUp';
      const delta = event.key === increaseKey ? 16 : event.key === decreaseKey ? -16 : 0;
      if (delta) { event.preventDefault(); update(size + delta); }
    }}
  />;
}
