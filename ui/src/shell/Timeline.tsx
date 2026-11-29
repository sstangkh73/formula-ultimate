import { Pause, Play, StepBack, StepForward } from 'lucide-react';
import { useEffect, useRef, useState } from 'react';

export function Timeline({ timeS, index, onIndexChange, playIntervalMs = 50 }: { timeS?: number[]; index: number; onIndexChange: (index: number) => void; playIntervalMs?: number }) {
  const count = timeS?.length ?? 0;
  const hasSamples = count > 0;
  const [playing, setPlaying] = useState(false);
  const indexRef = useRef(index);
  indexRef.current = index;
  const onIndexChangeRef = useRef(onIndexChange);
  onIndexChangeRef.current = onIndexChange;
  const timerRef = useRef<ReturnType<typeof setInterval> | undefined>(undefined);
  useEffect(() => { setPlaying(false); if (timerRef.current) clearInterval(timerRef.current); timerRef.current = undefined; indexRef.current = 0; }, [timeS]);
  useEffect(() => () => { if (timerRef.current) clearInterval(timerRef.current); }, []);
  useEffect(() => {
    if (!playing || !hasSamples) return;
    const stride = Math.max(1, Math.ceil(count / 200));
    timerRef.current = setInterval(() => {
      const next = Math.min(count - 1, indexRef.current + stride);
      indexRef.current = next; onIndexChangeRef.current(next);
      if (next === count - 1) { clearInterval(timerRef.current); timerRef.current = undefined; setPlaying(false); }
    }, playIntervalMs);
    return () => { if (timerRef.current) clearInterval(timerRef.current); timerRef.current = undefined; };
  }, [playing, hasSamples, count, playIntervalMs]);
  const togglePlay = () => {
    if (!hasSamples) return;
    if (playing) { setPlaying(false); return; }
    if (index >= count - 1) { indexRef.current = 0; onIndexChange(0); }
    setPlaying(true);
  };
  const setStep = (delta: number) => onIndexChange(Math.max(0, Math.min(count - 1, index + delta)));
  const time = hasSamples ? (timeS?.[Math.max(0, Math.min(count - 1, index))] ?? 0) : 0;
  return (
    <section className="fu-timeline" data-testid="timeline">
      <button type="button" aria-label={playing ? 'Pause' : 'Play'} disabled={!hasSamples} onClick={togglePlay}>
        {playing ? <Pause size={15} /> : <Play size={15} />}
      </button>
      <button type="button" aria-label="Step back" disabled={!hasSamples} onClick={() => setStep(-1)}>
        <StepBack size={15} />
      </button>
      <button type="button" aria-label="Step forward" disabled={!hasSamples} onClick={() => setStep(1)}>
        <StepForward size={15} />
      </button>
      <input type="range" min="0" max={Math.max(0, count - 1)} step="1" value={hasSamples ? index : 0} disabled={!hasSamples} aria-label="Timeline position" onChange={(event) => onIndexChange(Number(event.target.value))} />
      <span className="fu-num" data-testid="timeline-time">t = {time.toFixed(1)} s{hasSamples ? <span className="fu-timeline-samples"> (sample {Math.min(count, Math.max(0, index) + 1)}/{count})</span> : null}</span>
    </section>
  );
}
