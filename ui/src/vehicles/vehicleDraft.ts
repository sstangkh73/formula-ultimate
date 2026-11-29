import type { Corridor, Study, Telemetry, Vehicle } from '../api/types';

export function vehicleDraft(study: Study, vehicle: Vehicle): Record<string, string> {
  return Object.fromEntries(study.parameters.map((parameter) => {
    const value = vehicle.parameters[parameter.name];
    return [parameter.name, String(Number.isFinite(value) ? value : parameter.default)];
  }));
}

export function exportFileName(name: string): string {
  const safe = name.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '');
  return `${safe || 'vehicle'}.json`;
}

export function circuitFromTelemetry(telemetry: Telemetry, claim?: string): Corridor | null {
  const xs = telemetry.channels.x_m?.values ?? [];
  const ys = telemetry.channels.y_m?.values ?? [];
  const points: [number, number][] = [];
  for (let index = 0; index < Math.min(xs.length, ys.length); index += 1) {
    const x = xs[index];
    const y = ys[index];
    if (typeof x === 'number' && Number.isFinite(x) && typeof y === 'number' && Number.isFinite(y)) points.push([x, y]);
  }
  if (points.length < 2) return null;
  return { corridor_id: 'aero_lap synthetic circuit', closed_loop: true, points, claim_level: claim ?? 'Level-0 synthetic circuit' };
}

export async function readJsonFile(file: File): Promise<unknown> {
  try { return JSON.parse(await file.text()) as unknown; }
  catch { throw new Error(`${file.name || 'File'} is not valid JSON`); }
}
