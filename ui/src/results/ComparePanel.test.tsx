import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import type { CompareResult, Telemetry } from '../api/types';
import { ComparePanel } from './ComparePanel';

afterEach(cleanup);

const runs = [
  { run_id: 'run-one', study_id: 'study', status: 'completed' },
  { run_id: 'run-two', study_id: 'study', status: 'failed' },
  { run_id: 'run-other', study_id: 'other', status: 'completed' },
  { run_id: 'run-live', study_id: 'study', status: 'running' },
];
const result: CompareResult = { claim_level: 'Level-0', primary_metric: 'lap_time_s', metrics: { lap_time_s: { unit: 's', values: [10, null], delta_from_first: [0, null] } }, parameters: { mass: { unit: 'kg', values: [1, 2], delta_from_first: [0, 1] } } };
const telemetry: Telemetry = { time_s: [0, 1], channels: { speed_mps: { unit: 'm/s', values: [1, 2] } } };

describe('ComparePanel', () => {
  it('lists terminal runs and enforces selection rules', () => {
    render(<ComparePanel runs={runs} compareRuns={vi.fn()} />);
    expect(screen.queryByTestId('compare-select-run-live')).toBeNull();
    fireEvent.click(screen.getByTestId('compare-select-run-one'));
    expect((screen.getByTestId('compare-select-run-other') as HTMLInputElement).disabled).toBe(true);
    expect((screen.getByTestId('compare-run') as HTMLButtonElement).disabled).toBe(true);
  });
  it('compares in tick order and renders nulls, deltas, and primary row', async () => {
    const compareRuns = vi.fn(async () => result);
    render(<ComparePanel runs={runs} compareRuns={compareRuns} />);
    fireEvent.click(screen.getByTestId('compare-select-run-one'));
    fireEvent.click(screen.getByTestId('compare-select-run-two'));
    fireEvent.click(screen.getByTestId('compare-run'));
    await waitFor(() => expect(compareRuns).toHaveBeenCalledWith(['run-one', 'run-two']));
    expect(screen.getByTestId('compare-row-lap_time_s').className).toContain('is-primary');
    expect(screen.getByTestId('compare-row-lap_time_s').textContent).toContain('—');
    expect(screen.getByTestId('compare-parameter-row-mass').textContent).toContain('1');
  });
  it('draws completed telemetry only and reports errors', async () => {
    const compareRuns = vi.fn(async () => result);
    const getTelemetry = vi.fn(async (id: string) => { if (id === 'run-one') return telemetry; throw new Error('telemetry failed'); });
    render(<ComparePanel runs={runs} compareRuns={compareRuns} getTelemetry={getTelemetry} />);
    fireEvent.click(screen.getByTestId('compare-select-run-one')); fireEvent.click(screen.getByTestId('compare-select-run-two')); fireEvent.click(screen.getByTestId('compare-run'));
    await waitFor(() => expect(screen.getByTestId('compare-overlay-path')).toBeTruthy());
    expect(getTelemetry).toHaveBeenCalledTimes(1);
  });
  it('shows compare failures', async () => {
    render(<ComparePanel runs={runs} compareRuns={vi.fn(async () => { throw new Error('compare failed'); })} />);
    fireEvent.click(screen.getByTestId('compare-select-run-one')); fireEvent.click(screen.getByTestId('compare-select-run-two')); fireEvent.click(screen.getByTestId('compare-run'));
    await waitFor(() => expect(screen.getByTestId('compare-error').textContent).toContain('compare failed'));
  });
  it('reports a telemetry fetch failure', async () => {
    const compareRuns = vi.fn(async () => result);
    render(<ComparePanel runs={[runs[0], { ...runs[1], run_id: 'run-three', status: 'completed' }]} compareRuns={compareRuns} getTelemetry={vi.fn(async () => { throw new Error('overlay failed'); })} />);
    fireEvent.click(screen.getByTestId('compare-select-run-one')); fireEvent.click(screen.getByTestId('compare-select-run-three')); fireEvent.click(screen.getByTestId('compare-run'));
    await waitFor(() => expect(screen.getByTestId('compare-overlay-error').textContent).toContain('overlay failed'));
  });
  it('keeps the compared columns when the ticks change afterwards', async () => {
    const compareRuns = vi.fn(async () => result);
    render(<ComparePanel runs={runs} compareRuns={compareRuns} />);
    fireEvent.click(screen.getByTestId('compare-select-run-one'));
    fireEvent.click(screen.getByTestId('compare-select-run-two'));
    fireEvent.click(screen.getByTestId('compare-run'));
    await waitFor(() => expect(screen.getByTestId('compare-table')).toBeTruthy());
    fireEvent.click(screen.getByTestId('compare-select-run-two'));
    const headers = Array.from(screen.getByTestId('compare-table').querySelectorAll('th')).map((cell) => cell.textContent);
    expect(headers).toEqual(['Metric', 'Unit', 'run-one', 'run-two', 'Δ run-two']);
    expect(screen.getByTestId('compare-row-lap_time_s').querySelectorAll('td')).toHaveLength(5);
  });
});
