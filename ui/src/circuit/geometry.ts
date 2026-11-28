export type Point = [number, number];

export interface Bounds {
  minX: number;
  maxX: number;
  minY: number;
  maxY: number;
}

export interface Projection {
  (x: number, y: number): Point;
  scale: number;
}

const finite = (value: number | null | undefined): value is number => typeof value === 'number' && Number.isFinite(value);

export function boundsOf(polylines: Array<Array<[number | null, number | null]>>): Bounds | null {
  const values: Point[] = [];
  for (const polyline of polylines) {
    for (const [x, y] of polyline) {
      if (finite(x) && finite(y)) values.push([x, y]);
    }
  }
  if (!values.length) return null;
  return {
    minX: Math.min(...values.map(([x]) => x)),
    maxX: Math.max(...values.map(([x]) => x)),
    minY: Math.min(...values.map(([, y]) => y)),
    maxY: Math.max(...values.map(([, y]) => y)),
  };
}

export function makeProjection(bounds: Bounds, width: number, height: number, padding: number): Projection {
  const spanX = Math.max(bounds.maxX - bounds.minX, 1);
  const spanY = Math.max(bounds.maxY - bounds.minY, 1);
  const scale = Math.min((width - 2 * padding) / spanX, (height - 2 * padding) / spanY);
  const drawnWidth = spanX * scale;
  const drawnHeight = spanY * scale;
  const left = (width - drawnWidth) / 2;
  const top = (height - drawnHeight) / 2;
  const project = ((x: number, y: number): Point => [
    left + (x - bounds.minX) * scale,
    top + (bounds.maxY - y) * scale,
  ]) as Projection;
  project.scale = scale;
  return project;
}

const formatNumber = (value: number) => Number(value.toFixed(2)).toString();

export function polylinePath(points: Array<Point>, project: (x: number, y: number) => Point, closed = false): string {
  if (!points.length) return '';
  const [firstX, firstY] = project(...points[0]);
  const commands = [`M ${formatNumber(firstX)} ${formatNumber(firstY)}`];
  for (const [x, y] of points.slice(1)) {
    const [px, py] = project(x, y);
    commands.push(`L ${formatNumber(px)} ${formatNumber(py)}`);
  }
  return commands.join(' ') + (closed ? ' Z' : '');
}

export interface SpeedSegment {
  x1: number;
  y1: number;
  x2: number;
  y2: number;
  speed: number;
}

export function speedSegments(x: Array<number | null>, y: Array<number | null>, speed: Array<number | null>): SpeedSegment[] {
  const segments: SpeedSegment[] = [];
  for (let index = 0; index < Math.min(x.length, y.length, speed.length) - 1; index += 1) {
    const x1 = x[index]; const y1 = y[index]; const x2 = x[index + 1]; const y2 = y[index + 1]; const currentSpeed = speed[index];
    if (finite(x1) && finite(y1) && finite(x2) && finite(y2) && finite(currentSpeed)) {
      segments.push({ x1, y1, x2, y2, speed: currentSpeed });
    }
  }
  return segments;
}

const stops = [
  [43, 92, 138],
  [105, 183, 255],
  [243, 189, 84],
] as const;

export function speedColour(speed: number, min: number, max: number): string {
  if (max <= min) return '#69b7ff';
  const position = Math.max(0, Math.min(1, (speed - min) / (max - min))) * 2;
  const lower = Math.min(1, Math.floor(position));
  const fraction = position - lower;
  const a = stops[lower];
  const b = stops[Math.min(lower + 1, stops.length - 1)];
  const rgb = a.map((value, index) => Math.round(value + (b[index] - value) * fraction));
  return `#${rgb.map((value) => value.toString(16).padStart(2, '0')).join('')}`;
}

export function finiteRange(values: Array<number | null>): { min: number; max: number } | null {
  const finiteValues = values.filter(finite);
  if (!finiteValues.length) return null;
  return { min: Math.min(...finiteValues), max: Math.max(...finiteValues) };
}
