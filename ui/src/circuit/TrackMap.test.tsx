import { cleanup, render, screen } from '@testing-library/react';
import { afterEach, describe, expect, it } from 'vitest';
import type { Corridor, Telemetry } from '../api/types';
import { TrackMap } from './TrackMap';

afterEach(cleanup);

const corridor: Corridor = {
  corridor_id: 'synthetic_circle_left_r50', closed_loop: true, length_m: 10, claim_level: 'Level-0 synthetic',
  points: [[0, 0], [10, 0], [10, 10]],
};
const transform = { scale: 1, offsetX: 0, offsetY: 0 };

const telemetry: Telemetry = {
  time_s: [0, 1, 2, 3],
  channels: {
    x_m: { unit: 'm', values: [0, 1, 2, 3] },
    y_m: { unit: 'm', values: [0, 1, 1, 2] },
    speed_mps: { unit: 'm/s', values: [1, 2, 3, 4] },
  },
};

describe('TrackMap', () => {
  it('renders the centreline, speed segments, and legend', () => {
    render(<TrackMap corridor={corridor} telemetry={telemetry} transform={transform} />);
    expect(screen.getByTestId('track-map')).toBeTruthy();
    expect(screen.getByTestId('track-centreline').getAttribute('d')).toContain('Z');
    expect(screen.getAllByTestId('car-path-segment')).toHaveLength(3);
    expect(screen.getByTestId('speed-legend').textContent).toContain('m/s');
    expect(screen.getByTestId('track-claim').textContent).toContain('Level-0 synthetic');
  });

  it('keeps the scale bar between 60 and 200 px at any zoom', () => {
    for (const scale of [0.2, 1, 8]) {
      render(<TrackMap corridor={corridor} transform={{ scale, offsetX: 0, offsetY: 0 }} />);
      const bar = screen.getByTestId('scale-bar');
      const length = Number(bar.getAttribute('x2')) - Number(bar.getAttribute('x1'));
      expect(length).toBeGreaterThanOrEqual(60);
      expect(length).toBeLessThanOrEqual(200);
      cleanup();
    }
  });

  it('breaks the car path at null samples when the speed channel is missing', () => {
    const noSpeed: Telemetry = {
      time_s: [0, 1, 2, 3],
      channels: { x_m: { unit: 'm', values: [0, 1, null, 3] }, y_m: { unit: 'm', values: [0, 1, 1, 2] } },
    };
    render(<TrackMap corridor={corridor} telemetry={noSpeed} transform={transform} />);
    expect(screen.getAllByTestId('car-path-segment')).toHaveLength(1);
    expect(screen.getByTestId('speed-legend').textContent).toContain('speed channel missing');
  });

  it('shows the empty-run overlay without telemetry', () => {
    render(<TrackMap corridor={corridor} transform={transform} />);
    expect(screen.getByText('No corridor_lap run on this corridor yet')).toBeTruthy();
  });
});
