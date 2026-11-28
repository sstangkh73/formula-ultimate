import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, describe, expect, it } from 'vitest';
import { TelemetryChart } from './TelemetryChart';

afterEach(cleanup);

const telemetry = {
  time_s: [0, 1, 2],
  channels: {
    speed_mps: { unit: 'm/s', values: [1, 2, 3] },
    remaining_energy_j: { unit: 'J', values: [3, 2, 1] },
    temperature_k: { unit: 'K', values: [300, 301, 302] },
    lap_index: { unit: '1', values: [0, 1, 1] },
  },
};
describe('TelemetryChart', () => {
  it('renders, toggles, moves a shared cursor, and marks events', () => {
    render(<TelemetryChart telemetry={telemetry} markers={[1]} />);
    expect(screen.getAllByTestId(/telemetry-path-/)).toHaveLength(3);
    fireEvent.click(screen.getByTestId('channel-toggle-speed_mps'));
    expect(screen.queryByTestId('telemetry-strip-speed_mps')).toBeNull();
    fireEvent.click(screen.getByTestId('channel-toggle-lap_index'));
    const strip = screen.getByTestId('telemetry-strip-remaining_energy_j') as unknown as SVGElement;
    Object.defineProperty(strip, 'getBoundingClientRect', { value: () => ({ left: 0, width: 600 }) });
    fireEvent.mouseMove(strip, { clientX: 300 });
    expect(screen.getAllByTestId('telemetry-cursor').length).toBe(3);
    expect(screen.getByTestId('telemetry-readout').textContent).toContain('remaining_energy_j = 2 J');
    expect(screen.getAllByTestId('telemetry-marker').length).toBeGreaterThan(0);
  });

  it('ignores selected channels missing from rerendered telemetry', () => {
    const { rerender } = render(<TelemetryChart telemetry={telemetry} />);
    expect(() => rerender(
      <TelemetryChart
        telemetry={{
          time_s: [0, 1],
          channels: { remaining_energy_j: { unit: 'J', values: [3, 2] } },
        }}
      />,
    )).not.toThrow();
    expect(screen.getByTestId('telemetry-strip-remaining_energy_j')).toBeTruthy();
    expect(screen.queryByTestId('telemetry-strip-speed_mps')).toBeNull();
  });
});
