import { cleanup, render, screen } from '@testing-library/react';
import { afterEach, describe, expect, it } from 'vitest';
import { TrackMap } from './TrackMap';

afterEach(cleanup);

const corridor = { corridor_id: 'c1', closed_loop: false, length_m: 10, points: [[0, 0], [10, 0]] as [number, number][] };
const telemetry = { time_s: [0, 1], channels: { x_m: { unit: 'm', values: [1, null] }, y_m: { unit: 'm', values: [2, 3] } } };

describe('TrackMap car marker', () => {
  it('draws a marker for a valid sample only', () => { const { rerender } = render(<TrackMap corridor={corridor} telemetry={telemetry} transform={{ scale: 1, offsetX: 0, offsetY: 0 }} timeIndex={0} />); expect(screen.getAllByTestId('car-marker')).toHaveLength(1); rerender(<TrackMap corridor={corridor} telemetry={telemetry} transform={{ scale: 1, offsetX: 0, offsetY: 0 }} timeIndex={1} />); expect(screen.queryByTestId('car-marker')).toBeNull(); });
});
