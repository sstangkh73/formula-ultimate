import { describe, expect, it } from 'vitest';
import type { Study } from '../api/types';
import { defaultVariable, validateOptimizer } from './optimizer';

const study: Study = {
  study_id: 'demo', title: 'Demo', claim_level: 'Level-0', primary_metric: 'time',
  metrics: [], parameters: [
    { name: 'mass', label: 'Mass', unit: 'kg', default: 100, minimum: 80, maximum: 110, group: 'vehicle', description: '' },
    { name: 'bias', label: 'Bias', unit: '%', default: 0, minimum: -1, maximum: 1, group: 'vehicle', description: '' },
  ],
};

describe('optimizer defaults and validation', () => {
  it('starts with a ten percent range clamped to study bounds', () => {
    expect(defaultVariable(study, { mass: 100 })).toEqual({ name: 'mass', minimum: '90', maximum: '110' });
    expect(defaultVariable(study, { mass: 109 })).toEqual({ name: 'mass', minimum: '98.1', maximum: '110' });
  });

  it('uses ten percent of the range when the base is zero', () => {
    expect(defaultVariable(study, { bias: 0 }, 'bias')).toEqual({ name: 'bias', minimum: '-0.2', maximum: '0.2' });
  });

  it('reports invalid ranges and budget while accepting valid values', () => {
    const invalid = validateOptimizer(study, [{ name: 'mass', minimum: '105', maximum: '90' }], '1', true);
    expect(invalid.variables).toBeNull();
    expect(invalid.errors['var-0-range']).toBeTruthy();
    expect(invalid.errors.budget).toBeTruthy();
    const valid = validateOptimizer(study, [{ name: 'mass', minimum: '90', maximum: '105' }], '6', true);
    expect(valid.variables).toEqual([{ name: 'mass', minimum: 90, maximum: 105 }]);
    expect(valid.budget).toBe(6);
  });
});
