import { Box, Hand, Maximize, ZoomIn, ZoomOut } from 'lucide-react';
import { useState, type ReactNode } from 'react';
import type { ViewFace } from '../viewport3d/scene';

export interface ViewTransform {
  scale: number;
  offsetX: number;
  offsetY: number;
}

interface ViewportProps {
  studyTitle: string;
  transform: ViewTransform;
  onTransform: (value: ViewTransform) => void;
  content?: ReactNode;
  className?: string;
  view?: ViewFace;
  onViewChange?: (face: ViewFace) => void;
}

const MIN_SCALE = 0.2;
const MAX_SCALE = 8;

const clampScale = (scale: number) => Math.max(MIN_SCALE, Math.min(MAX_SCALE, scale));

export function Viewport({ studyTitle, transform, onTransform, content, className, view: controlledView, onViewChange }: ViewportProps) {
  const [internalView, setInternalView] = useState<ViewFace>('FRONT');
  const view = controlledView ?? internalView;
  const transformValue = `translate(${transform.offsetX} ${transform.offsetY}) scale(${transform.scale})`;
  const changeScale = (factor: number) => {
    onTransform({ ...transform, scale: clampScale(transform.scale * factor) });
  };
  const pan = () => onTransform({ ...transform, offsetX: transform.offsetX + 40 });
  const fit = () => onTransform({ scale: 1, offsetX: 0, offsetY: 0 });

  return (
    <section className={`fu-viewport${className ? ` ${className}` : ''}`} data-testid="viewport">
      {content ?? <svg viewBox="0 0 800 460" role="img" aria-label="CAD viewport">
        <defs>
          <pattern id="fu-grid" width="32" height="32" patternUnits="userSpaceOnUse">
            <path d="M 32 0 L 0 0 0 32" fill="none" stroke="var(--fu-border)" strokeWidth="1" />
          </pattern>
        </defs>
        <g transform={transformValue}>
          <rect width="800" height="460" fill="url(#fu-grid)" />
          <path
            d="M150 325 C240 170 580 170 670 325"
            fill="none"
            stroke="var(--fu-accent)"
            strokeWidth="5"
          />
          <text x="400" y="215" textAnchor="middle" fill="var(--fu-text-muted)">
            No run selected
          </text>
          <text x="400" y="245" textAnchor="middle" fill="var(--fu-text)">
            {studyTitle || 'No study loaded'}
          </text>
        </g>
      </svg>}
      <span className="fu-view-label">View: {view}</span>
      <div className="fu-view-cube" data-testid="view-cube">
        <span>VIEW</span>
        {(['TOP', 'FRONT', 'RIGHT'] as ViewFace[]).map((face) => (
          <button key={face} type="button" aria-label={`View ${face}`} aria-pressed={view === face} onClick={() => { setInternalView(face); onViewChange?.(face); }}>
            {face}
          </button>
        ))}
      </div>
      <div className="fu-nav-bar" data-testid="nav-bar">
        <button type="button" aria-label="Pan" onClick={pan}>
          <Hand size={15} />
        </button>
        <button type="button" aria-label="Zoom in" onClick={() => changeScale(1.25)}>
          <ZoomIn size={15} />
        </button>
        <button type="button" aria-label="Zoom out" onClick={() => changeScale(1 / 1.25)}>
          <ZoomOut size={15} />
        </button>
        <button type="button" aria-label="Fit" onClick={fit}>
          <Maximize size={15} />
        </button>
      </div>
      <Box className="fu-viewport-mark" size={22} />
    </section>
  );
}
