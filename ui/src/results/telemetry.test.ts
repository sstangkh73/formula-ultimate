import { describe, expect, it } from 'vitest';
import { buildPath, defaultChannels, formatValue, lapMarkers, nearestIndex, valueRange } from './telemetry';

describe('telemetry helpers', () => {
  it('finds nearest samples and clamps', () => {
    expect(nearestIndex([], 1)).toBe(-1); expect(nearestIndex([1, 3, 5], 3)).toBe(1);
    expect(nearestIndex([1, 3, 5], 2)).toBe(0); expect(nearestIndex([1, 3, 5], -1)).toBe(0); expect(nearestIndex([1, 3, 5], 9)).toBe(2);
  });
  it('finds lap markers and ranges', () => {
    expect(lapMarkers({ time_s: [0, 1, 2], channels: { lap_index: { unit: '1', values: [0, 1, 1] } } })).toEqual([1]);
    expect(valueRange([2, Number.NaN, 2])).toEqual([1, 3]); expect(valueRange([])).toEqual([-1, 1]);
  });
  it('builds inverted paths with gaps', () => {
    expect(buildPath([0, 1, 2], [0, Number.NaN, 2], 100, 80, [0, 2], [0, 2])).toBe('M 0.00 80.00 M 100.00 0.00');
  });
  it('selects defaults and formats values', () => {
    expect(defaultChannels(['x_m', 'speed_mps', 'temperature_k', 'remaining_energy_j'])).toEqual(['speed_mps', 'remaining_energy_j', 'temperature_k']);
    expect(formatValue(null)).toBe('—'); expect(formatValue(Number.NaN)).toBe('NaN'); expect(formatValue(1.23456789)).toBe('1.23457');
  });
});
