import type { Telemetry } from '../api/types';

export function nearestIndex(time: number[], t: number): number {
  if (time.length === 0) return -1;
  if (t <= time[0]) return 0;
  if (t >= time[time.length - 1]) return time.length - 1;
  let low = 0;
  let high = time.length - 1;
  while (low <= high) {
    const middle = Math.floor((low + high) / 2);
    if (time[middle] === t) return middle;
    if (time[middle] < t) low = middle + 1;
    else high = middle - 1;
  }
  return t - time[high] <= time[low] - t ? high : low;
}

export function lapMarkers(telemetry: Telemetry): number[] {
  const values = telemetry.channels.lap_index?.values;
  if (!values) return [];
  const markers: number[] = [];
  for (let index = 1; index < values.length; index += 1) {
    const current = values[index];
    const previous = values[index - 1];
    if (typeof current === 'number' && Number.isFinite(current) && typeof previous === 'number' && Number.isFinite(previous) && current > previous) {
      markers.push(telemetry.time_s[index]);
    }
  }
  return markers;
}

export function valueRange(values: Array<number | null | undefined>): [number, number] {
  const finite = values.filter((value): value is number => typeof value === 'number' && Number.isFinite(value));
  if (finite.length === 0) return [-1, 1];
  const minimum = Math.min(...finite);
  const maximum = Math.max(...finite);
  return minimum === maximum ? [minimum - 1, maximum + 1] : [minimum, maximum];
}

export function buildPath(
  time: number[], values: Array<number | null | undefined>, width: number, height: number,
  xRange: [number, number], yRange: [number, number],
): string {
  const xSpan = xRange[1] - xRange[0] || 1;
  const ySpan = yRange[1] - yRange[0] || 1;
  const commands: string[] = [];
  values.forEach((value, index) => {
    if (typeof value !== 'number' || !Number.isFinite(value)) return;
    const x = ((time[index] - xRange[0]) / xSpan) * width;
    const y = height - ((value - yRange[0]) / ySpan) * height;
    commands.push(`${index === 0 || typeof values[index - 1] !== 'number' || !Number.isFinite(values[index - 1]) ? 'M' : 'L'} ${x.toFixed(2)} ${y.toFixed(2)}`);
  });
  return commands.join(' ');
}

export function defaultChannels(names: string[]): string[] {
  const preferred = ['speed_mps', 'remaining_energy_j', 'temperature_k', 'lap_index', 'x_m', 'y_m'];
  const selected = preferred.filter((name) => names.includes(name)).slice(0, 3);
  return selected.length ? selected : names.slice(0, 3);
}

export function formatValue(value: number | null | undefined): string {
  if (value === null || value === undefined) return '—';
  if (Number.isNaN(value)) return 'NaN';
  if (value === Infinity) return 'Infinity';
  if (value === -Infinity) return '-Infinity';
  return Number(value.toPrecision(6)).toString();
}
