import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { ApiError } from '../api/client';
import { App } from '../App';
import type { RunRecord, Study } from '../api/types';

afterEach(cleanup);

const study: Study = {
  study_id: 'one',
  title: 'One',
  claim_level: 'Level-0',
  primary_metric: 'x',
  metrics: [],
  parameters: [{ name: 'mass', label: 'Mass', unit: 'kg', default: 800, minimum: 1, maximum: 1000, group: 'vehicle', description: 'Total mass' }],
};

const record = (run_id: string, status: RunRecord['status'], error: string | null = null): RunRecord => ({
  run_id,
  study_id: 'one',
  status,
  error,
  parameters: { mass: 800 },
  seed: 0,
});

function renderRunApp(client: Record<string, unknown>, pollIntervalMs = 1) {
  return render(<App client={client as never} pollIntervalMs={pollIntervalMs} />);
}

describe('useRunManager integration', () => {
  it('sends numeric parameters and passes queued, running, and completed', async () => {
    const statuses = [record('run-1', 'queued'), record('run-1', 'running'), record('run-1', 'completed')];
    const createRun = vi.fn(async (body: { study_id: string; parameters: Record<string, number>; seed: number }) => {
      expect(body).toEqual({ study_id: 'one', parameters: { mass: 800 }, seed: 0 });
      return statuses[0];
    });
    const getRun = vi.fn(async () => statuses.shift() ?? record('run-1', 'completed'));
    renderRunApp({ listStudies: async () => [study], createRun, getRun });
    await waitFor(() => expect(screen.getByTestId('run-button').hasAttribute('disabled')).toBe(false));
    fireEvent.click(screen.getByTestId('run-button'));
    await waitFor(() => expect(screen.getByTestId('run-status').textContent).toBe('completed'));
    expect(screen.getAllByTestId('run-item')).toHaveLength(1);
  });

  it('adds a second run to history', async () => {
    let runNumber = 0;
    const createRun = vi.fn(async () => record(`run-${++runNumber}`, 'completed'));
    renderRunApp({ listStudies: async () => [study], createRun });
    await waitFor(() => expect(screen.getByTestId('run-button').hasAttribute('disabled')).toBe(false));
    fireEvent.click(screen.getByTestId('run-button'));
    await waitFor(() => expect(screen.getAllByTestId('run-item')).toHaveLength(1));
    fireEvent.click(screen.getByTestId('run-button'));
    await waitFor(() => expect(screen.getAllByTestId('run-item')).toHaveLength(2));
  });

  it('shows invalid result errors', async () => {
    const createRun = vi.fn(async () => record('run-1', 'queued'));
    const getRun = vi.fn(async () => record('run-1', 'invalid', 'energy residual too large'));
    renderRunApp({ listStudies: async () => [study], createRun, getRun });
    await waitFor(() => expect(screen.getByTestId('run-button').hasAttribute('disabled')).toBe(false));
    fireEvent.click(screen.getByTestId('run-button'));
    await waitFor(() => expect(screen.getByTestId('run-status').textContent).toBe('invalid'));
    expect(screen.getByTestId('status-bar').textContent).toContain('energy residual too large');
  });

  it('shows create API errors', async () => {
    const createRun = vi.fn(async () => {
      throw new ApiError(422, 'commanded_tractive_force_n out of bounds');
    });
    renderRunApp({ listStudies: async () => [study], createRun });
    await waitFor(() => expect(screen.getByTestId('run-button').hasAttribute('disabled')).toBe(false));
    fireEvent.click(screen.getByTestId('run-button'));
    await waitFor(() => expect(screen.getByRole('alert').textContent).toContain('commanded_tractive_force_n'));
    expect(screen.getByTestId('run-status').textContent).toBe('error');
  });

  it('stops watching without late status changes', async () => {
    const createRun = vi.fn(async () => record('run-1', 'running'));
    const getRun = vi.fn(async () => record('run-1', 'running'));
    renderRunApp({ listStudies: async () => [study], createRun, getRun }, 5);
    await waitFor(() => expect(screen.getByTestId('run-button').hasAttribute('disabled')).toBe(false));
    fireEvent.click(screen.getByTestId('run-button'));
    await waitFor(() => expect(screen.getByTestId('run-status').textContent).toBe('running'));
    fireEvent.click(screen.getByTestId('stop-button'));
    expect(screen.getByTestId('run-status').textContent).toBe('stopped watching (server run not cancelled)');
    await new Promise((resolve) => setTimeout(resolve, 50));
    expect(screen.getByTestId('run-status').textContent).toBe('stopped watching (server run not cancelled)');
    expect(screen.getByTestId('stop-button').hasAttribute('disabled')).toBe(true);
    expect(screen.getByTestId('run-button').hasAttribute('disabled')).toBe(false);
  });

  it('submits once for two rapid clicks', async () => {
    let resolveCreate!: (value: RunRecord) => void;
    const createRun = vi.fn(() => new Promise<RunRecord>((resolve) => { resolveCreate = resolve; }));
    renderRunApp({ listStudies: async () => [study], createRun });
    await waitFor(() => expect(screen.getByTestId('run-button').hasAttribute('disabled')).toBe(false));
    fireEvent.click(screen.getByTestId('run-button'));
    fireEvent.click(screen.getByTestId('run-button'));
    expect(createRun).toHaveBeenCalledTimes(1);
    resolveCreate(record('run-1', 'completed'));
    await waitFor(() => expect(screen.getAllByTestId('run-item')).toHaveLength(1));
  });

  it('starts from the r shortcut', async () => {
    const createRun = vi.fn(async () => record('run-1', 'completed'));
    renderRunApp({ listStudies: async () => [study], createRun });
    await waitFor(() => expect(screen.getByTestId('run-button').hasAttribute('disabled')).toBe(false));
    fireEvent.keyDown(document.body, { key: 'r' });
    await waitFor(() => expect(createRun).toHaveBeenCalledTimes(1));
  });

  it('waits for pollIntervalMs', async () => {
    const createRun = vi.fn(async () => record('run-1', 'running'));
    const getRun = vi.fn(async () => record('run-1', 'running'));
    renderRunApp({ listStudies: async () => [study], createRun, getRun }, 30);
    await waitFor(() => expect(screen.getByTestId('run-button').hasAttribute('disabled')).toBe(false));
    fireEvent.click(screen.getByTestId('run-button'));
    await new Promise((resolve) => setTimeout(resolve, 100));
    expect(getRun.mock.calls.length).toBeLessThanOrEqual(6);
    fireEvent.click(screen.getByTestId('stop-button'));
  });

  it('sends a changed seed and validates an invalid seed', async () => {
    const createRun = vi.fn(async () => record('run-1', 'completed'));
    renderRunApp({ listStudies: async () => [study], createRun });
    await waitFor(() => expect(screen.getByTestId('run-button').hasAttribute('disabled')).toBe(false));
    fireEvent.change(screen.getByTestId('run-seed'), { target: { value: '7' } });
    fireEvent.click(screen.getByTestId('run-button'));
    await waitFor(() => expect(createRun).toHaveBeenCalledWith({ study_id: 'one', parameters: { mass: 800 }, seed: 7 }));
    cleanup();
    renderRunApp({ listStudies: async () => [study], createRun });
    await waitFor(() => expect(screen.getByTestId('run-button').hasAttribute('disabled')).toBe(false));
    fireEvent.change(screen.getByTestId('run-seed'), { target: { value: 'x' } });
    fireEvent.blur(screen.getByTestId('run-seed'));
    expect(screen.getByTestId('param-error-seed')).toBeTruthy();
    expect(screen.getByTestId('run-button').hasAttribute('disabled')).toBe(true);
  });
});
