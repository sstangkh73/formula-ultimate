import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import { ResidualsPanel } from './ResidualsPanel';
import { ReplayPanel } from './ReplayPanel';

const record = { run_id: 'r', study_id: 's', status: 'completed' as const, residuals: { finish_distance_residual_m: 1, depletion_energy_residual_j: null }, replay: { model_version: 'v1' }, result_sha256: 'a'.repeat(64) };
describe('result panels', () => {
  it('renders residual states and replay metadata', () => {
    render(<><ResidualsPanel record={record} /><ReplayPanel record={record} /></>);
    expect(screen.getByTestId('residual-row-finish_distance_residual_m').className).toContain('fu-residual-bad');
    expect(screen.getByRole('heading', { name: /residual/i })).toBeTruthy();
    expect(screen.getByText('not applicable')).toBeTruthy();
    expect(screen.getByTestId('replay-sha256').textContent).toBe('a'.repeat(64));
    expect(screen.getByText('v1')).toBeTruthy();
  });
});
