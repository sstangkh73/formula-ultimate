import { describe, expect, it } from 'vitest';
import { collectResiduals, residualUnit } from './residuals';
import type { RunRecord } from '../api/types';

const base = { run_id: 'r', study_id: 's', status: 'completed' as const };
describe('residual helpers', () => {
  it('maps units and states and merges metric residuals', () => {
    expect(residualUnit('a_j')).toBe('J');
    expect(residualUnit('a_m')).toBe('m');
    expect(residualUnit('a_rad')).toBe('rad');
    expect(residualUnit('a')).toBe('1');
    const rows = collectResiduals({
      ...base,
      residuals: {
        energy_j: 2,
        finish_m: null,
        heading_rad: 'NaN' as unknown as number,
      },
      metrics: { total_residual_j: 0, energy_j: 99 },
    } as RunRecord);
    expect(rows.find((row) => row.name === 'energy_j')?.state).toBe('out_of_tolerance');
    expect(rows.find((row) => row.name === 'finish_m')?.state).toBe('not_applicable');
    expect(rows.find((row) => row.name === 'heading_rad')?.state).toBe('non_finite');
    expect(rows.filter((row) => row.name === 'energy_j')).toHaveLength(1);
    expect(rows.find((row) => row.name === 'total_residual_j')?.state).toBe('within');
  });

  it('handles missing residuals', () => {
    expect(collectResiduals(base)).toEqual([]);
  });
});
