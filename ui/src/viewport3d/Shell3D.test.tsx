import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { App } from '../App';
import type { Circuit, Corridor, RunRecord, Study, Telemetry } from '../api/types';

afterEach(cleanup);

const study: Study = { study_id: 'corridor_lap', title: 'Corridor lap', claim_level: 'Level-0', primary_metric: 'lap_time_s', metrics: [], parameters: [{ name: 'energy_j', label: 'Energy', unit: 'J', default: 100, minimum: 1, maximum: 1000, group: 'energy', description: 'Energy' }] };
const corridors: Corridor[] = [{ corridor_id: 'corridor-a', closed_loop: true, length_m: 10, claim_level: 'A', points: [[0, 0], [10, 0]] }];
const circuits: Circuit[] = [{ circuit_id: 'circuit-a', name: 'Test circuit', country: 'Testland', lap_length_m: 3337, race_laps: 78, turns: 19, has_centreline: false }];
const telemetry: Telemetry = { time_s: [0, 1, 2], channels: { x_m: { unit: 'm', values: [0, 1, 2] }, y_m: { unit: 'm', values: [0, 0, 0] }, speed_mps: { unit: 'm/s', values: [1, 2, 3] } } };

describe('Shell 3D circuit view', () => {
  it('switches views, controls the cube, and replays a car marker', async () => {
    const queued: RunRecord = { run_id: 'run-corridor', study_id: 'corridor_lap', status: 'queued', parameters: { energy_j: 100 }, seed: 0 };
    const completed: RunRecord = { ...queued, status: 'completed', replay: { corridor_id: 'corridor-a' } };
    const cameras: Array<{ x: number; y: number; z: number }> = [];
    const renderer = { setSize: vi.fn(), setPixelRatio: vi.fn(), render: vi.fn((_scene: unknown, camera: { position: { x: number; y: number; z: number } }) => cameras.push({ x: camera.position.x, y: camera.position.y, z: camera.position.z })), dispose: vi.fn() };
    const client = { listStudies: async () => [study], listCircuits: async () => circuits, listCorridors: async () => corridors, createRun: vi.fn(async () => queued), getRun: vi.fn(async () => completed), getTelemetry: vi.fn(async () => telemetry) };
    render(<App client={client} pollIntervalMs={1} createRenderer3D={() => renderer} />);
    await waitFor(() => expect(screen.getByTestId('run-button').hasAttribute('disabled')).toBe(false)); fireEvent.click(screen.getByTestId('run-button')); await waitFor(() => expect(screen.getByTestId('run-status').textContent).toBe('completed')); fireEvent.click(screen.getByTestId('workspace-circuit')); await waitFor(() => expect(screen.getByTestId('track-map')).toBeTruthy());
    fireEvent.click(screen.getByTestId('view-mode-3d')); expect(screen.getByTestId('track-view-3d')).toBeTruthy(); const initialCamera = cameras.at(-1); fireEvent.click(screen.getByLabelText('View TOP')); expect(screen.getByLabelText('View TOP').getAttribute('aria-pressed')).toBe('true'); expect(cameras.at(-1)?.z).not.toBe(initialCamera?.z);
    await waitFor(() => expect(screen.getByLabelText('Timeline position').hasAttribute('disabled')).toBe(false)); fireEvent.change(screen.getByLabelText('Timeline position'), { target: { value: '1' } }); expect(screen.getByTestId('timeline-time').textContent).toContain('1.0'); fireEvent.click(screen.getByTestId('view-mode-2d')); expect(screen.getByTestId('track-map')).toBeTruthy(); expect(screen.getByTestId('car-marker')).toBeTruthy();
  });
});
