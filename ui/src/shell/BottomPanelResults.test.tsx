import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { App } from '../App';
import type { RunRecord, Study, Telemetry } from '../api/types';

afterEach(cleanup);

const study: Study = {
  study_id: 'one',
  title: 'One',
  claim_level: 'Level-0',
  primary_metric: 'race_time_s',
  metrics: [],
  parameters: [
    {
      name: 'mass',
      label: 'Mass',
      unit: 'kg',
      default: 800,
      minimum: 1,
      maximum: 1000,
      group: 'vehicle',
      description: 'Total mass',
    },
  ],
};

const queued: RunRecord = {
  run_id: 'run-1',
  study_id: 'one',
  status: 'queued',
  parameters: { mass: 800 },
  seed: 0,
};

const completed: RunRecord = {
  ...queued,
  status: 'completed',
  residuals: { finish_distance_residual_m: 0 },
  result_sha256: 'a'.repeat(64),
};

const telemetry: Telemetry = {
  time_s: [0, 1, 2],
  channels: {
    speed_mps: { unit: 'm/s', values: [1, 2, 3] },
    remaining_energy_j: { unit: 'J', values: [3, 2, 1] },
  },
};

function renderApp(getTelemetry: () => Promise<Telemetry>) {
  return render(
    <App
      client={{
        listStudies: async () => [study],
        createRun: async () => queued,
        getRun: async () => completed,
        getTelemetry,
      }}
      pollIntervalMs={1}
    />,
  );
}

describe('BottomPanel results integration', () => {
  it('shows telemetry, replay, and residual results after a completed run', async () => {
    const getTelemetry = vi.fn(async () => telemetry);
    renderApp(getTelemetry);
    await waitFor(() => expect(screen.getByTestId('run-button').hasAttribute('disabled')).toBe(false));
    fireEvent.click(screen.getByTestId('run-button'));
    await waitFor(() => expect(screen.getByTestId('run-status').textContent).toBe('completed'));
    await waitFor(() => expect(screen.getByTestId('telemetry-chart').querySelector('svg')).toBeTruthy());
    expect(getTelemetry).toHaveBeenCalledTimes(1);
    fireEvent.click(screen.getByTestId('tab-replay'));
    expect(screen.getByTestId('bottom-panel').textContent).toContain('a'.repeat(64));
    fireEvent.click(screen.getByTestId('tab-residuals'));
    expect(screen.getByTestId('bottom-panel').textContent?.toLowerCase()).toContain('residual');
  });

  it('shows telemetry errors', async () => {
    renderApp(async () => {
      throw new Error('telemetry unavailable');
    });
    await waitFor(() => expect(screen.getByTestId('run-button').hasAttribute('disabled')).toBe(false));
    fireEvent.click(screen.getByTestId('run-button'));
    await waitFor(() => expect(screen.getByTestId('run-status').textContent).toBe('completed'));
    await waitFor(() => expect(screen.getByTestId('telemetry-error').textContent).toContain('telemetry unavailable'));
  });
});
