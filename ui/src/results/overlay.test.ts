import { describe, expect, it } from 'vitest';
import type { Telemetry } from '../api/types';
import { overlayChannels, overlayPaths } from './overlay';

const first: Telemetry = { time_s: [0, 1, 2], channels: { speed_mps: { unit: 'm/s', values: [1, 2, 3] }, x_m: { unit: 'm', values: [0, 1, 2] } } };
const second: Telemetry = { time_s: [1, 3], channels: { speed_mps: { unit: 'm/s', values: [2, 4] }, y_m: { unit: 'm', values: [1, 2] } } };

describe('telemetry overlays', () => {
  it('finds common sorted channels', () => {
    expect(overlayChannels([first, second])).toEqual(['speed_mps']);
    expect(overlayChannels([])).toEqual([]);
  });
  it('uses shared ranges and emits one path per telemetry', () => {
    const result = overlayPaths([first, second], 'speed_mps', 100, 50);
    expect(result.xRange).toEqual([0, 3]);
    expect(result.yRange).toEqual([1, 4]);
    expect(result.paths).toHaveLength(2);
    expect(result.paths.every((path) => path.length > 0)).toBe(true);
    expect(overlayPaths([first], 'missing', 100, 50).paths).toEqual(['']);
  });
});
