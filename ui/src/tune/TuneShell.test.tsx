import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { App } from '../App';
import type { AssistantResponse, OptimizationRequest, OptimizationResult, RunRecord, Study } from '../api/types';

afterEach(cleanup);
const study: Study = { study_id: 'study', title: 'Tune study', claim_level: 'Level-0', primary_metric: 'metric', metrics: [{ name: 'metric', label: 'Metric', unit: 's', direction: 'minimize' }], parameters: [{ name: 'mass', label: 'Mass', unit: 'kg', default: 10, minimum: 1, maximum: 100, group: 'vehicle', description: '' }] };
const run: RunRecord = { run_id: 'run-1', study_id: 'study', status: 'completed', parameters: { mass: 10 }, seed: 0, metrics: { metric: 12 }, claim_level: 'Level-0' };
function renderApp(client: Record<string, unknown> = {}) { return render(<App client={{ listStudies: async () => [study], ...client } as never} pollIntervalMs={0} />); }

describe('AI Tune shell', () => {
  it('posts defaults, polls optimizer results, and shows best only when available', async () => {
    let body: OptimizationRequest | undefined; let polls = 0;
    const createOptimization = vi.fn(async (next: OptimizationRequest) => { body = next; return { optimization_id: 'opt-1', status: 'running', metric: 'metric', metric_unit: 's', direction: 'minimize', claim_level: 'Level-0', budget: 6, evaluations: [], baseline: null, best: null }; });
    const getOptimization = vi.fn(async () => { polls += 1; const best = polls > 1 ? { index: 0, run_id: 'run-1', parameters: { mass: 9 }, metric_value: 8 } : null; return { optimization_id: 'opt-1', status: polls > 2 ? 'completed' : 'running', metric: 'metric', metric_unit: 's', direction: 'minimize', claim_level: 'Level-0', budget: 6, evaluations: polls > 2 ? [{ index: 0, parameters: { mass: 9 }, run_id: 'run-1', status: 'completed', metric_value: 8 }] : [], baseline: best ? { run_id: 'base', parameters: { mass: 10 }, metric_value: 12 } : null, best }; });
    renderApp({ createOptimization, getOptimization });
    fireEvent.click(screen.getByTestId('workspace-ai-tune'));
    await waitFor(() => expect((screen.getByTestId('optimizer-start') as HTMLButtonElement).disabled).toBe(false));
    fireEvent.click(screen.getByTestId('optimizer-start'));
    await waitFor(() => expect(createOptimization).toHaveBeenCalled());
    expect(body?.study_id).toBe('study'); expect(body?.base_parameters).toEqual({ mass: 10 }); expect(body?.variables).toEqual([{ name: 'mass', minimum: 9, maximum: 11 }]); expect(body?.budget).toBe(6); expect(body?.seed).toBe(0);
    await waitFor(() => expect(screen.getByTestId('optimizer-best').textContent).toContain('Best'));
    expect(screen.getByTestId('optimizer-best').textContent).toContain('8');
  });

  it('explains a terminal run and starts a suggestion run', async () => {
    const createRun = vi.fn(async (_body: { study_id: string; parameters: Record<string, number>; seed: number }) => run);
    const explainRun = vi.fn(async (): Promise<AssistantResponse> => ({ provider: 'fake', model: null, text: 'Try a lower mass.', evidence_note: 'Level-0 evidence', suggestions: [{ parameter: 'mass', value: 9, rationale: 'Lower drag.' }] }));
    renderApp({ createRun, getRun: vi.fn(), explainRun });
    fireEvent.click(screen.getByTestId('workspace-ai-tune'));
    await waitFor(() => expect((screen.getByTestId('assistant-explain') as HTMLButtonElement).disabled).toBe(true));
    fireEvent.click(screen.getByTestId('run-button'));
    await waitFor(() => expect((screen.getByTestId('assistant-explain') as HTMLButtonElement).disabled).toBe(false));
    fireEvent.click(screen.getByTestId('assistant-explain'));
    await waitFor(() => expect(screen.getByTestId('assistant-provider').textContent).toContain('fake'));
    expect(screen.getByTestId('assistant-text').textContent).toContain('Try a lower mass.');
    fireEvent.click(screen.getByTestId('assistant-apply-0'));
    await waitFor(() => expect(createRun).toHaveBeenCalledTimes(2));
    expect(createRun.mock.calls[1][0]).toMatchObject({ study_id: 'study', parameters: { mass: 9 }, seed: 0 });
  });
});
