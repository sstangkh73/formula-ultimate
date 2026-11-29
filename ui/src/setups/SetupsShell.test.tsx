import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { App } from '../App';
import type { RunRecord, Setup, Study } from '../api/types';

afterEach(cleanup);

const study: Study = { study_id: 'study', title: 'Test study', claim_level: 'Level-0', primary_metric: 'metric', metrics: [], parameters: [
  { name: 'mass', label: 'Mass', unit: 'kg', default: 10, minimum: 1, maximum: 100, group: 'vehicle', description: '' },
  { name: 'energy', label: 'Energy', unit: 'J', default: 20, minimum: 1, maximum: 100, group: 'vehicle', description: '' },
] };
const setup = (id: string, name: string, mass: number, energy = 20): Setup => ({ setup_id: id, name, study_id: 'study', parameters: { mass, energy }, created_at: '2026-11-29T00:00:00Z' });

function renderApp(client: Record<string, unknown> = {}) {
  return render(<App client={{ listStudies: async () => [study], ...client } as never} />);
}

describe('setups workspace', () => {
  it('loads once and saves current numeric parameters', async () => {
    const saved: Setup[] = [];
    const listSetups = vi.fn(async () => [...saved]);
    const createSetup = vi.fn(async (body: { name: string; study_id: string; parameters: Record<string, number> }) => {
      const record = setup('new-id', body.name, body.parameters.mass, body.parameters.energy);
      saved.push(record);
      return record;
    });
    renderApp({ listSetups, createSetup });
    fireEvent.click(screen.getByTestId('workspace-setup'));
    await waitFor(() => expect(listSetups).toHaveBeenCalledTimes(1));
    expect((screen.getByTestId('setup-save') as HTMLButtonElement).disabled).toBe(true);
    fireEvent.change(screen.getByTestId('setup-name'), { target: { value: ' Fast ' } });
    fireEvent.click(screen.getByTestId('setup-save'));
    await waitFor(() => expect(createSetup).toHaveBeenCalledWith({ name: 'Fast', study_id: 'study', parameters: { mass: 10, energy: 20 } }));
    await waitFor(() => expect(screen.getAllByTestId('setup-item')).toHaveLength(1));
    expect(listSetups).toHaveBeenCalledTimes(2);
    expect(screen.getByTestId('setup-item').textContent).toContain('Fast');
  });
  it('blocks invalid values and loads setup values and diffs', async () => {
    const listSetups = vi.fn(async () => [setup('one-id', 'One', 10), setup('two-id', 'Two', 15)]);
    renderApp({ listSetups, createSetup: vi.fn() }); fireEvent.click(screen.getByTestId('workspace-setup'));
    await waitFor(() => expect(screen.getByTestId('setup-diff-summary').textContent).toContain('1 of 2'));
    expect(screen.getByTestId('setup-diff-row-mass').className).toContain('is-changed');
    fireEvent.change(screen.getByTestId('param-mass'), { target: { value: '1000' } }); fireEvent.blur(screen.getByTestId('param-mass'));
    expect((screen.getByTestId('setup-save') as HTMLButtonElement).disabled).toBe(true); expect(screen.getByTestId('setup-save-blocked')).toBeTruthy();
    fireEvent.click(screen.getAllByTestId('setup-load')[0]);
    expect((screen.getByTestId('param-mass') as HTMLInputElement).value).toBe('10');
  });
  it('shows save errors', async () => {
    const createSetup = vi.fn(async () => { throw new Error('save failed'); });
    renderApp({ listSetups: async () => [], createSetup }); fireEvent.click(screen.getByTestId('workspace-setup')); await waitFor(() => screen.getByTestId('setups-panel'));
    fireEvent.change(screen.getByTestId('setup-name'), { target: { value: 'Bad' } }); fireEvent.click(screen.getByTestId('setup-save'));
    await waitFor(() => expect(screen.getByTestId('setups-error').textContent).toContain('save failed'));
  });
  it('shows two completed runs in the Results compare panel', async () => {
    const queued: RunRecord = { run_id: 'run-one', study_id: 'study', status: 'queued', parameters: { mass: 10, energy: 20 }, seed: 0 };
    let count = 0;
    const createRun = vi.fn(async () => ({ ...queued, run_id: `run-${++count}` }));
    const getRun = vi.fn(async (id: string) => ({ ...queued, run_id: id, status: 'completed' as const }));
    renderApp({ createRun, getRun, listSetups: async () => [] });
    await waitFor(() => expect((screen.getByTestId('run-button') as HTMLButtonElement).disabled).toBe(false));
    fireEvent.click(screen.getByTestId('run-button')); await waitFor(() => expect(screen.getByTestId('run-status').textContent).toBe('completed'));
    fireEvent.click(screen.getByTestId('run-button')); await waitFor(() => expect(screen.getByTestId('run-status').textContent).toBe('completed'));
    fireEvent.click(screen.getByTestId('workspace-results'));
    await waitFor(() => { expect(screen.getByTestId('compare-select-run-1')).toBeTruthy(); expect(screen.getByTestId('compare-select-run-2')).toBeTruthy(); });
  });
});
