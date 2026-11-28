import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { App } from '../App';
import type { Circuit, Corridor, RunRecord, Study, Telemetry } from '../api/types';

afterEach(cleanup);

const study: Study = {
  study_id: 'corridor_lap', title: 'Corridor lap', claim_level: 'Level-0', primary_metric: 'lap_time_s', metrics: [],
  parameters: [{ name: 'energy_j', label: 'Energy', unit: 'J', default: 100, minimum: 1, maximum: 1000, group: 'energy', description: 'Energy' }],
};
const corridors: Corridor[] = [
  { corridor_id: 'corridor-a', closed_loop: true, length_m: 10, claim_level: 'A', points: [[0, 0], [10, 0]] },
  { corridor_id: 'corridor-b', closed_loop: false, length_m: 20, claim_level: 'B', points: [[0, 0], [0, 20]] },
];
const circuits: Circuit[] = [{ circuit_id: 'circuit-a', name: 'Test circuit', country: 'Testland', lap_length_m: 3337, race_laps: 78, turns: 19, has_centreline: false }];

function renderApp(catalogueClient = { listCircuits: vi.fn(async () => circuits), listCorridors: vi.fn(async () => corridors) }) {
  return { ...catalogueClient, ...render(<App client={{ listStudies: async () => [study], ...catalogueClient }} />) };
}

describe('circuit workspace', () => {
  it('loads catalogues only on first circuit entry and selects corridors', async () => {
    const client = { listCircuits: vi.fn(async () => circuits), listCorridors: vi.fn(async () => corridors) };
    renderApp(client);
    expect(client.listCircuits).toHaveBeenCalledTimes(0);
    fireEvent.click(screen.getByTestId('workspace-circuit'));
    await waitFor(() => expect(screen.getByTestId('track-map')).toBeTruthy());
    expect(client.listCircuits).toHaveBeenCalledTimes(1);
    expect(client.listCorridors).toHaveBeenCalledTimes(1);
    expect(screen.getAllByTestId('circuit-card')).toHaveLength(1);
    fireEvent.click(screen.getByTestId('corridor-option-corridor-b'));
    expect(screen.getByTestId('corridor-option-corridor-b').getAttribute('aria-pressed')).toBe('true');
    expect(screen.getByTestId('track-map').getAttribute('aria-label')).toContain('corridor-b');
    expect(screen.getByTestId('track-claim').textContent).toContain('B');
    fireEvent.click(screen.getByTestId('workspace-simulate'));
    fireEvent.click(screen.getByTestId('workspace-circuit'));
    expect(client.listCircuits).toHaveBeenCalledTimes(1);
  });

  it('shows catalogue failures in the alert and console', async () => {
    const client = { listCircuits: vi.fn(async () => { throw new Error('catalogue offline'); }), listCorridors: vi.fn(async () => corridors) };
    renderApp(client);
    fireEvent.click(screen.getByTestId('workspace-circuit'));
    await waitFor(() => expect(screen.getByRole('alert').textContent).toContain('catalogue offline'));
    fireEvent.click(screen.getByTestId('tab-console'));
    expect(screen.getByRole('tabpanel').textContent).toContain('Catalogue error: catalogue offline');
  });

  it('selects the replay corridor and draws its car path after a completed run', async () => {
    const queued: RunRecord = { run_id: 'run-corridor', study_id: 'corridor_lap', status: 'queued', parameters: { energy_j: 100 }, seed: 0 };
    const completed: RunRecord = { ...queued, status: 'completed', replay: { corridor_id: 'corridor-b' } };
    const telemetry: Telemetry = {
      time_s: [0, 1, 2, 3],
      channels: {
        x_m: { unit: 'm', values: [0, 0, 0, 0] },
        y_m: { unit: 'm', values: [0, 1, 2, 3] },
        speed_mps: { unit: 'm/s', values: [1, 2, 3, 4] },
      },
    };
    const client = { listCircuits: vi.fn(async () => circuits), listCorridors: vi.fn(async () => corridors), createRun: vi.fn(async () => queued), getRun: vi.fn(async () => completed), getTelemetry: vi.fn(async () => telemetry) };
    render(<App client={{ listStudies: async () => [study], ...client }} pollIntervalMs={1} />);
    await waitFor(() => expect(screen.getByTestId('run-button').hasAttribute('disabled')).toBe(false));
    fireEvent.click(screen.getByTestId('run-button'));
    await waitFor(() => expect(screen.getByTestId('run-status').textContent).toBe('completed'));
    fireEvent.click(screen.getByTestId('workspace-circuit'));
    await waitFor(() => expect(screen.getByTestId('track-map')).toBeTruthy());
    await waitFor(() => expect(screen.getByTestId('corridor-option-corridor-b').getAttribute('aria-pressed')).toBe('true'));
    await waitFor(() => expect(screen.getAllByTestId('car-path-segment')).toHaveLength(3));
  });
});
