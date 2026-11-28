import { Pause, Play, StepBack, StepForward } from 'lucide-react';
export function Timeline() {
  return (
    <section className="fu-timeline" data-testid="timeline">
      <button type="button" aria-label="Play" disabled>
        <Play size={15} />
      </button>
      <button type="button" aria-label="Step back" disabled>
        <StepBack size={15} />
      </button>
      <button type="button" aria-label="Step forward" disabled>
        <StepForward size={15} />
      </button>
      <input type="range" min="0" max="1" disabled aria-label="Timeline position" />
      <span className="fu-num">t = 0.0 s</span>
      <Pause size={14} className="fu-timeline-hint" />
    </section>
  );
}
