import { cleanup } from '@testing-library/react';
import { afterEach, describe, expect, it } from 'vitest';
import { carSample, cameraPose, pathSegmentArrays } from './scene';

afterEach(cleanup);

const bounds = { minX: 0, maxX: 10, minY: 0, maxY: 20 };

describe('scene helpers', () => {
  it('creates the documented camera poses and pan directions', () => {
    const top = cameraPose('TOP', bounds, 1, 0);
    const front = cameraPose('FRONT', bounds, 1, 0);
    const right = cameraPose('RIGHT', bounds, 1, 0);
    expect(top.target).toEqual([5, 10, 0]); expect(top.up).toEqual([0, 1, 0]); expect(top.position[2]).toBeGreaterThan(top.target[2]);
    expect(front.up).toEqual([0, 0, 1]); expect(front.position[1]).toBeLessThan(front.target[1]); expect(front.position[2]).toBeGreaterThan(0);
    expect(right.up).toEqual([0, 0, 1]); expect(right.position[0]).toBeGreaterThan(right.target[0]); expect(right.position[2]).toBeGreaterThan(0);
    expect(cameraPose('TOP', bounds, 2, 0).position[2] - top.target[2]).toBeCloseTo((top.position[2] - top.target[2]) / 2);
    expect(cameraPose('TOP', bounds, 1, 40).target[0]).toBeLessThan(top.target[0]);
    expect(cameraPose('FRONT', bounds, 1, 40).target[0]).toBeLessThan(front.target[0]);
    expect(cameraPose('RIGHT', bounds, 1, 40).target[1]).toBeLessThan(right.target[1]);
  });
  it('breaks path segments at invalid samples and emits normalized colours', () => {
    const result = pathSegmentArrays([0, 1, null, 3], [0, 1, 2, 3], [1, 2, 3, 4], 0.05);
    expect(result.segmentCount).toBe(1); expect(result.positions.length).toBe(6); expect([...result.colours].every((value) => value >= 0 && value <= 1)).toBe(true);
  });
  it('reads valid car samples only', () => {
    const telemetry = { time_s: [0], channels: { x_m: { unit: 'm', values: [2] }, y_m: { unit: 'm', values: [3] } } };
    expect(carSample(telemetry, 0)).toEqual({ x: 2, y: 3 }); expect(carSample(telemetry, 1)).toBeNull();
    expect(carSample({ ...telemetry, channels: { x_m: { unit: 'm', values: [null] }, y_m: telemetry.channels.y_m } }, 0)).toBeNull(); expect(carSample(undefined, 0)).toBeNull();
  });
});
