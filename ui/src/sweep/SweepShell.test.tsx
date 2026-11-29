import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { App } from '../App';
import type { Study, SweepRequest, SweepResult } from '../api/types';

afterEach(cleanup);

const study: Study = {
  study_id: 'study',
  title: 'Sweep study',
  claim_level: 'Level-0',
  primary_metric: 'metric',
  metrics: [{ name: 'metric', label: 'Lap time', unit: 's', direction: 'minimize' }],
  parameters: [
    { name: 'mass', label: 'Mass', unit: 'kg', default: 10, minimum: 1, maximum: 100, group: 'vehicle', description: '' },
    { name: 'energy', label: 'Energy', unit: 'J', default: 20, minimum: 1, maximum: 100, group: 'vehicle', description: '' },
  ],
};

function result(body: SweepRequest, status: 'running' | 'completed', failed = -1): SweepResult {
  const points = body.axes.reduce<Array<Record<string, number>>>(
    (all, axis) => all.length
      ? all.flatMap((item) => axis.values.map((value) => ({ ...item, [axis.name]: value })))
      : axis.values.map((value) => ({ [axis.name]: value })),
    [],
  );
  return {
    sweep_id: 'sweep-1', study_id: body.study_id, status, metric: 'metric', metric_unit: 's', direction: 'minimize', claim_level: 'Level-0',
    axes: body.axes.map((axis) => ({ ...axis, unit: axis.name === 'mass' ? 'kg' : 'J' })), point_count: points.length,
    best: { index: 0, run_id: 'run-0', parameters: points[0], metric_value: 1 },
    points: points.map((parameters, index) => ({ index, parameters, run_id: `run-${index}`, status: index === failed ? 'failed' : status === 'completed' ? 'completed' : 'running', metric_value: index === failed ? null : index + 1, error: index === failed ? 'failed point' : undefined })),
  };
}

function renderApp(client: Record<string, unknown> = {}, selectedStudy = study) {
  return render(<App client={{ listStudies: async () => [selectedStudy], ...client } as never} pollIntervalMs={0} />);
}

async function waitForStudy() {
  await waitFor(() => {
    expect(screen.getByTestId('sweep-axis-0-min')).toBeTruthy();
    expect((screen.getByTestId('sweep-start') as HTMLButtonElement).disabled).toBe(false);
  });
}

describe('sweep shell', () => {
  it('posts a 1D sweep, polls, shows a missing point and logs completion', async () => {
    let body: SweepRequest | undefined; let polls = 0;
    const createSweep = vi.fn(async (next: SweepRequest) => { body = next; return result(next, 'running', 2); });
    const getSweep = vi.fn(async () => result(body!, polls++ === 0 ? 'running' : 'completed', 2));
    renderApp({ createSweep, getSweep });
    await waitForStudy();
    fireEvent.click(screen.getByTestId('sweep-start'));
    await waitFor(() => expect(createSweep).toHaveBeenCalled());
    expect(body?.study_id).toBe('study'); expect(body?.base_parameters).toEqual({ mass: 10, energy: 20 }); expect(body?.seed).toBe(0); expect(body?.axes[0].values).toHaveLength(5); expect(body?.axes[0].values[0]).toBeGreaterThanOrEqual(8); expect(body?.axes[0].values[4]).toBeLessThanOrEqual(12);
    await waitFor(() => expect(screen.getByTestId('sweep-status').textContent).toContain('5/5'));
    expect(screen.getAllByTestId('sweep-point')).toHaveLength(4);
    expect(screen.getAllByTestId('sweep-missing')).toHaveLength(1);
    expect(screen.getAllByTestId('sweep-point').find((element) => element.getAttribute('data-best') === 'true')).toBeTruthy();
    fireEvent.click(screen.getByTestId('tab-console')); await waitFor(() => expect(screen.getByText(/Sweep completed/)).toBeTruthy());
  });
  it('renders a 2D heatmap and supports ribbon dimensions', async () => {
    let body: SweepRequest | undefined;
    const createSweep = vi.fn(async (next: SweepRequest) => { body = next; return result(next, 'completed', 3); });
    renderApp({ createSweep, getSweep: vi.fn() });
    await waitForStudy();
    fireEvent.click(screen.getByRole('button', { name: /2D sweep/ }));
    expect((screen.getByTestId('sweep-dimensions') as HTMLSelectElement).value).toBe('2');
    fireEvent.click(screen.getByTestId('sweep-start'));
    await waitFor(() => expect(screen.getByTestId('sweep-heatmap')).toBeTruthy());
    const cells = screen.getAllByTestId('sweep-cell');
    expect(body?.axes).toHaveLength(2);
    expect(cells).toHaveLength(16);
    expect(cells.find((element) => element.getAttribute('data-best') === 'true')).toBeTruthy();
    expect(document.querySelector('.fu-sweep-cell-missing')).toBeTruthy();
    expect(screen.getByTestId('sweep-legend')).toBeTruthy();
    expect(cells[1].getAttribute('x')).toBe(cells[0].getAttribute('x'));
    expect(Number(cells[1].getAttribute('y'))).toBeLessThan(Number(cells[0].getAttribute('y')));
  });
  it('disables start for sweep and parameter validation errors', async () => {
    renderApp();
    await waitForStudy();
    fireEvent.change(screen.getByTestId('sweep-axis-0-min'), { target: { value: '12' } });
    fireEvent.change(screen.getByTestId('sweep-axis-0-max'), { target: { value: '8' } });
    expect((screen.getByTestId('sweep-start') as HTMLButtonElement).disabled).toBe(true);
    expect(screen.getByTestId('sweep-error-axis-0-min')).toBeTruthy();
    fireEvent.change(screen.getByTestId('param-mass'), { target: { value: '1000' } });
    fireEvent.blur(screen.getByTestId('param-mass'));
    expect((screen.getByTestId('sweep-start') as HTMLButtonElement).disabled).toBe(true);
  });
  it('shows API errors and closes back to the default viewport', async () => {
    renderApp({ createSweep: vi.fn(async () => { throw new Error('sweep failed'); }), getSweep: vi.fn() });
    await waitForStudy();
    fireEvent.click(screen.getByTestId('sweep-start'));
    await waitFor(() => expect(screen.getByRole('alert').textContent).toContain('sweep failed'));
    fireEvent.click(screen.getByTestId('tab-console'));
    expect(screen.getByText(/Sweep error/)).toBeTruthy();
    fireEvent.click(screen.getByTestId('sweep-close'));
    expect(screen.queryByTestId('sweep-result')).toBeNull();
    expect(screen.getByRole('img', { name: 'CAD viewport' })).toBeTruthy();
  });

  it('keeps sweep drafts when a parameter form value changes', async () => {
    renderApp();
    await waitForStudy();
    fireEvent.change(screen.getByTestId('sweep-axis-0-min'), { target: { value: '9' } });
    fireEvent.change(screen.getByTestId('param-energy'), { target: { value: '21' } });
    expect((screen.getByTestId('sweep-axis-0-min') as HTMLInputElement).value).toBe('9');
  });
});
