import { describe, expect, it } from 'vitest';
import type { Setup, Study } from '../api/types';
import { diffParameters, setupsForStudy } from './diff';

const study: Study = { study_id: 's', title: 'Study', claim_level: 'Level-0', primary_metric: 'm', metrics: [], parameters: [
  { name: 'mass', label: 'Mass', unit: 'kg', default: 1, minimum: 0, maximum: 10, group: 'g', description: '' },
  { name: 'energy', label: 'Energy', unit: 'J', default: 2, minimum: 0, maximum: 10, group: 'g', description: '' },
] };

describe('setup diff helpers', () => {
  it('keeps study order and reports deltas and changes', () => {
    expect(diffParameters(study, { mass: 2, energy: 3 }, { mass: 4, energy: 3 })).toEqual([
      { name: 'mass', label: 'Mass', unit: 'kg', a: 2, b: 4, delta: 2, changed: true },
      { name: 'energy', label: 'Energy', unit: 'J', a: 3, b: 3, delta: 0, changed: false },
    ]);
  });
  it('uses null for missing and non-finite values', () => {
    const rows = diffParameters(study, { mass: Number.NaN }, { energy: 4 });
    expect(rows[0]).toMatchObject({ a: null, b: null, delta: null, changed: false });
    expect(rows[1]).toMatchObject({ a: null, b: 4, delta: null, changed: true });
  });
  it('filters setups by study', () => {
    const setups: Setup[] = [{ setup_id: 'a', name: 'A', study_id: 's', parameters: {} }, { setup_id: 'b', name: 'B', study_id: 'other', parameters: {} }];
    expect(setupsForStudy(setups, 's').map((setup) => setup.name)).toEqual(['A']);
  });
});
