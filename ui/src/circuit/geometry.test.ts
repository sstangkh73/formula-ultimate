import { describe, expect, it } from 'vitest';
import { finiteRange, makeProjection, polylinePath, speedColour, speedSegments } from './geometry';

describe('circuit geometry', () => {
  it('uses one scale, flips y, and handles zero spans', () => {
    const projection = makeProjection({ minX: 0, maxX: 10, minY: 0, maxY: 5 }, 200, 200, 20);
    expect(projection.scale).toBe(16);
    expect(projection(0, 0)[1]).toBeGreaterThan(projection(0, 5)[1]);
    const straight = makeProjection({ minX: 0, maxX: 0, minY: 0, maxY: 10 }, 200, 200, 20);
    expect(straight(0, 5).every(Number.isFinite)).toBe(true);
  });

  it('formats open and closed paths', () => {
    const project = (x: number, y: number) => [x, y] as [number, number];
    expect(polylinePath([[0, 0], [1.234, 2]], project)).toBe('M 0 0 L 1.23 2');
    expect(polylinePath([[0, 0], [1, 1]], project, true)).toContain(' Z');
  });

  it('skips pairs touching null or NaN without interpolation', () => {
    expect(speedSegments([0, 1, null, 3, 4], [0, 1, 2, NaN, 4], [1, 2, 3, 4, 5])).toEqual([
      { x1: 0, y1: 0, x2: 1, y2: 1, speed: 1 },
    ]);
  });

  it('maps speed endpoints and degenerate ranges', () => {
    expect(speedColour(0, 0, 10)).toBe('#2b5c8a');
    expect(speedColour(10, 0, 10)).toBe('#f3bd54');
    expect(speedColour(5, 5, 5)).toBe('#69b7ff');
  });

  it('ignores null values in ranges', () => {
    expect(finiteRange([null, 3, NaN, 1])).toEqual({ min: 1, max: 3 });
    expect(finiteRange([null, NaN])).toBeNull();
  });
});
