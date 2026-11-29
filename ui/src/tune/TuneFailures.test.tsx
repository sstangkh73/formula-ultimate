import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { App } from '../App';
import { ApiError } from '../api/client';
import type { OptimizationResult, RunRecord, Study } from '../api/types';

afterEach(cleanup);
const study: Study = { study_id: 'study', title: 'Tune study', claim_level: 'Level-0', primary_metric: 'metric', metrics: [{ name: 'metric', label: 'Metric', unit: 's', direction: 'minimize' }], parameters: [{ name: 'mass', label: 'Mass', unit: 'kg', default: 10, minimum: 1, maximum: 100, group: 'vehicle', description: '' }] };
const run: RunRecord = { run_id: 'run-1', study_id: 'study', status: 'completed', parameters: { mass: 10 }, seed: 0, metrics: { metric: 12 }, claim_level: 'Level-0' };
function record(status: string, best: OptimizationResult['best'], error: string | null = null): OptimizationResult {
  return { optimization_id: 'opt-1', status, metric: 'metric', metric_unit: 's', direction: 'minimize', claim_level: 'Level-0', budget: 6, error, evaluations: best ? [{ index: 0, parameters: best.parameters, run_id: best.run_id, status: 'completed', metric_value: best.metric_value }] : [], baseline: best ? { run_id: best.run_id, parameters: best.parameters, metric_value: best.metric_value } : null, best };
}
function renderApp(client: Record<string, unknown>) { return render(<App client={{ listStudies: async () => [study], ...client } as never} pollIntervalMs={0} />); }
async function startOptimizer() {
  fireEvent.click(screen.getByTestId('workspace-ai-tune'));
  await waitFor(() => expect((screen.getByTestId('optimizer-start') as HTMLButtonElement).disabled).toBe(false));
  fireEvent.click(screen.getByTestId('optimizer-start'));
}

describe('AI Tune progress and failures', () => {
  it('labels a running best as best so far and disables start while running', async () => {
    const best = { index: 0, run_id: 'run-0', parameters: { mass: 10 }, metric_value: 12 };
    const getOptimization = vi.fn(async () => record('running', best));
    renderApp({ createOptimization: vi.fn(async () => record('queued', null)), getOptimization });
    await startOptimizer();
    await waitFor(() => expect(screen.getByTestId('optimizer-best').textContent).toContain('Best so far'));
    expect(screen.getByTestId('optimizer-progress').textContent).toContain('1/6');
    expect((screen.getByTestId('optimizer-start') as HTMLButtonElement).disabled).toBe(true);
    expect(screen.queryByTestId('optimizer-apply-best')).toBeNull();
  });

  it('shows the optimizer error and logs a failed optimization', async () => {
    renderApp({ createOptimization: vi.fn(async () => record('queued', null)), getOptimization: vi.fn(async () => record('failed', null, 'model diverged')) });
    await startOptimizer();
    await waitFor(() => expect(screen.getByTestId('optimizer-progress').textContent).toContain('failed'));
    expect(screen.queryByTestId('optimizer-best')).toBeNull();
    fireEvent.click(screen.getByTestId('tab-console'));
    await waitFor(() => expect(screen.getByText(/Optimizer failed: model diverged/)).toBeTruthy());
  });

  it('shows a request error from the optimizer API', async () => {
    renderApp({ createOptimization: vi.fn(async () => { throw new ApiError(422, 'variables: mass out of bounds'); }), getOptimization: vi.fn() });
    await startOptimizer();
    await waitFor(() => expect(screen.getByTestId('optimizer-error').textContent).toContain('variables: mass out of bounds'));
  });

  it('shows the 503 detail when no assistant provider is configured and invents no text', async () => {
    const explainRun = vi.fn(async () => { throw new ApiError(503, 'No assistant provider: set ANTHROPIC_API_KEY or FU_ASSISTANT_PROVIDER=fake'); });
    renderApp({ createRun: vi.fn(async () => run), getRun: vi.fn(), explainRun });
    fireEvent.click(screen.getByTestId('workspace-ai-tune'));
    await waitFor(() => expect(screen.getByTestId('run-button')).toBeTruthy());
    fireEvent.click(screen.getByTestId('run-button'));
    await waitFor(() => expect((screen.getByTestId('assistant-explain') as HTMLButtonElement).disabled).toBe(false));
    fireEvent.click(screen.getByTestId('assistant-explain'));
    await waitFor(() => expect(screen.getByTestId('assistant-error').textContent).toContain('ANTHROPIC_API_KEY'));
    expect(screen.queryByTestId('assistant-text')).toBeNull();
  });

  it('names the run the reply explains', async () => {
    const explainRun = vi.fn(async () => ({ provider: 'fake', model: null, text: 'Explained.', suggestions: [], evidence_note: 'untested' }));
    renderApp({ createRun: vi.fn(async () => run), getRun: vi.fn(), explainRun });
    fireEvent.click(screen.getByTestId('workspace-ai-tune'));
    await waitFor(() => expect(screen.getByTestId('run-button')).toBeTruthy());
    fireEvent.click(screen.getByTestId('run-button'));
    await waitFor(() => expect((screen.getByTestId('assistant-explain') as HTMLButtonElement).disabled).toBe(false));
    fireEvent.click(screen.getByTestId('assistant-explain'));
    await waitFor(() => expect(screen.getByTestId('assistant-explained-run').textContent).toContain('run-1'));
    expect(explainRun).toHaveBeenCalledWith('run-1');
  });
});
