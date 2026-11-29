import type { Corridor, Telemetry } from '../api/types';
import type { ViewTransform } from '../shell/Viewport';
import { boundsOf, finiteRange, makeProjection, polylinePath, speedColour, speedSegments } from './geometry';
import { carSample } from '../viewport3d/scene';

export function TrackMap({ corridor, telemetry, transform, timeIndex }: { corridor: Corridor; telemetry?: Telemetry; transform: ViewTransform; timeIndex?: number }) {
  const xValues = telemetry?.channels.x_m?.values ?? [];
  const yValues = telemetry?.channels.y_m?.values ?? [];
  const speedValues = telemetry?.channels.speed_mps?.values;
  const bounds = boundsOf([
    corridor.points,
    xValues.map((x, index) => [x, yValues[index] ?? null]),
  ]);
  const safeBounds = bounds ?? { minX: 0, maxX: 1, minY: 0, maxY: 1 };
  const project = makeProjection(safeBounds, 800, 460, 40);
  const centreline = polylinePath(corridor.points, project, corridor.closed_loop);
  const segments = speedValues ? speedSegments(xValues, yValues, speedValues) : [];
  const speedRange = speedValues ? finiteRange(speedValues) : null;
  // Without a speed channel the path is still drawn segment by segment, so null samples break it.
  const fallbackSegments = telemetry && !speedValues ? speedSegments(xValues, yValues, xValues.map(() => 0)) : [];
  const overlayText = `${corridor.claim_level ?? 'Level-0 synthetic corridor'} · ${corridor.corridor_id}`;
  const pixelsPerMetre = project.scale * transform.scale;
  const scaleCandidates = [0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000];
  const scaleLength = scaleCandidates.find((value) => pixelsPerMetre * value >= 60 && pixelsPerMetre * value <= 200)
    ?? scaleCandidates.reduce((best, value) => (Math.abs(pixelsPerMetre * value - 120) < Math.abs(pixelsPerMetre * best - 120) ? value : best));

  return (
    <svg data-testid="track-map" viewBox="0 0 800 460" role="img" aria-label={`Track map ${corridor.corridor_id}`}>
      <defs>
        <linearGradient id="fu-speed-gradient" x1="0" x2="1">
          <stop offset="0" stopColor="#2b5c8a" />
          <stop offset="0.5" stopColor="#69b7ff" />
          <stop offset="1" stopColor="#f3bd54" />
        </linearGradient>
      </defs>
      <g transform={`translate(${transform.offsetX} ${transform.offsetY}) scale(${transform.scale})`}>
        <path data-testid="track-centreline" d={centreline} fill="none" stroke="var(--fu-text-muted)" strokeWidth="3" vectorEffect="non-scaling-stroke" />
        {corridor.points[0] && <circle cx={project(...corridor.points[0])[0]} cy={project(...corridor.points[0])[1]} r="5" fill="var(--fu-warning)" />}
        {speedRange && segments.map((segment, index) => {
          const [x1, y1] = project(segment.x1, segment.y1);
          const [x2, y2] = project(segment.x2, segment.y2);
          return <line data-testid="car-path-segment" key={`${index}-${segment.x1}-${segment.y1}`} x1={x1} y1={y1} x2={x2} y2={y2} stroke={speedColour(segment.speed, speedRange.min, speedRange.max)} strokeWidth="4" vectorEffect="non-scaling-stroke" />;
        })}
        {fallbackSegments.map((segment, index) => {
          const [x1, y1] = project(segment.x1, segment.y1);
          const [x2, y2] = project(segment.x2, segment.y2);
          return <line data-testid="car-path-segment" key={`${index}-${segment.x1}-${segment.y1}`} x1={x1} y1={y1} x2={x2} y2={y2} stroke="var(--fu-accent)" strokeWidth="4" vectorEffect="non-scaling-stroke" />;
        })}
        {timeIndex !== undefined && (() => { const sample = carSample(telemetry, timeIndex); return sample ? <circle data-testid="car-marker" cx={project(sample.x, sample.y)[0]} cy={project(sample.x, sample.y)[1]} r="6" fill="#f3bd54" stroke="var(--fu-bg)" strokeWidth="2" vectorEffect="non-scaling-stroke" /> : null; })()}
      </g>
      {telemetry && speedRange ? (
        <g data-testid="speed-legend">
          <rect x="20" y="40" width="150" height="10" fill="url(#fu-speed-gradient)" />
          <text x="20" y="65" fill="var(--fu-text-muted)" fontSize="12">min {speedRange.min.toFixed(1)} m/s</text>
          <text x="170" y="65" textAnchor="end" fill="var(--fu-text-muted)" fontSize="12">max {speedRange.max.toFixed(1)} m/s</text>
        </g>
      ) : telemetry ? <text data-testid="speed-legend" x="20" y="55" fill="var(--fu-text-muted)" fontSize="12">speed channel missing</text> : <text x="20" y="55" fill="var(--fu-text-muted)" fontSize="12">No corridor_lap run on this corridor yet</text>}
      <text data-testid="track-claim" x="20" y="425" fill="var(--fu-text-muted)" fontSize="12">{overlayText}</text>
      <line data-testid="scale-bar" x1="560" y1="425" x2={560 + pixelsPerMetre * scaleLength} y2="425" stroke="var(--fu-text)" strokeWidth="3" />
      <text x="560" y="445" fill="var(--fu-text-muted)" fontSize="12">{scaleLength} m</text>
    </svg>
  );
}
