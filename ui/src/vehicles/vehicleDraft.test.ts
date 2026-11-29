import { describe, expect, it } from 'vitest';
import type { Study, Telemetry, Vehicle } from '../api/types';
import { circuitFromTelemetry, exportFileName, readJsonFile, vehicleDraft } from './vehicleDraft';

const study: Study = { study_id: 'aero_lap_race', title: 'Aero', claim_level: 'Level-0', primary_metric: 'lap_time_s', metrics: [], parameters: [
  { name: 'a', label: 'A', unit: 'm', default: 1, minimum: 0, maximum: 2, group: 'g', description: '' },
  { name: 'b', label: 'B', unit: 'm', default: 2, minimum: 0, maximum: 3, group: 'g', description: '' },
] };
const vehicle: Vehicle = { vehicle_id: 'v', name: 'V', study_id: study.study_id, parameters: { a: 4, b: Number.NaN }, builtin: false, has_model: false };

describe('vehicle helpers', () => {
  it('creates a study-aligned draft and safe export name', () => { expect(vehicleDraft(study, vehicle)).toEqual({ a: '4', b: '2' }); expect(exportFileName(' My Car / 2 ')).toBe('my-car-2.json'); expect(exportFileName('!!!')).toBe('vehicle.json'); });
  it('builds a closed synthetic circuit from finite telemetry', () => {
    const telemetry: Telemetry = { time_s: [0, 1, 2], channels: { x_m: { unit: 'm', values: [0, 1, Infinity] }, y_m: { unit: 'm', values: [0, 2, 3] } } };
    expect(circuitFromTelemetry(telemetry)?.points).toEqual([[0, 0], [1, 2]]);
    expect(circuitFromTelemetry(telemetry)?.closed_loop).toBe(true);
    expect(circuitFromTelemetry({ time_s: [], channels: { x_m: { unit: 'm', values: [1] }, y_m: { unit: 'm', values: [2] } } })).toBeNull();
  });
  it('reads JSON and rejects invalid files', async () => { await expect(readJsonFile(new File(['{"x":1}'], 'v.json'))).resolves.toEqual({ x: 1 }); await expect(readJsonFile(new File(['bad'], 'bad.json'))).rejects.toThrow('not valid JSON'); });
});
