import { describe, expect, it } from 'vitest';
import type { Study } from '../api/types';
import { colourFor, defaultAxis, heatmapCells, linspace, validateAxes } from './grid';

const study: Study = {
  study_id: 'study', title: 'Study', claim_level: 'Level-0', primary_metric: 'lap_time_s',
  metrics: [{ name: 'lap_time_s', label: 'Lap time', unit: 's', direction: 'minimize' }],
  parameters: [
    { name: 'mass', label: 'Mass', unit: 'kg', default: 10, minimum: 1, maximum: 100, group: 'vehicle', description: '' },
    { name: 'energy', label: 'Energy', unit: 'J', default: 20, minimum: 1, maximum: 100, group: 'vehicle', description: '' },
  ],
};

describe('sweep grid helpers', () => {
  it('creates inclusive evenly spaced values', () => expect(linspace(2, 10, 5)).toEqual([2, 4, 6, 8, 10]));
  it('clamps default axes and falls back to full bounds at zero', () => {
    expect(defaultAxis(study.parameters[0], 90, 5)).toEqual({ name: 'mass', min: '72', max: '100', steps: '5' });
    expect(defaultAxis({ ...study.parameters[0], default: 0, minimum: -1, maximum: 1 }, 0, 4)).toEqual({ name: 'mass', min: '-1', max: '1', steps: '4' });
  });
  it('validates bounds, ordering, steps, repeats, and grid size', () => {
    expect(validateAxes(study, [{ name: 'mass', min: '0', max: '10', steps: '5' }]).errors['axis-0-min']).toContain('kg');
    expect(validateAxes(study, [{ name: 'mass', min: '10', max: '10', steps: '5' }]).errors['axis-0-min']).toContain('less');
    expect(validateAxes(study, [{ name: 'mass', min: '1', max: '10', steps: '1' }]).errors['axis-0-steps']).toContain('2');
    expect(validateAxes(study, [{ name: 'mass', min: '1', max: '10', steps: '21' }]).errors['axis-0-steps']).toContain('20');
    expect(validateAxes(study, [{ name: 'mass', min: '1', max: '10', steps: '2.5' }]).errors['axis-0-steps']).toBeTruthy();
    expect(validateAxes(study, [{ name: 'mass', min: '1', max: '10', steps: '2' }, { name: 'mass', min: '2', max: '20', steps: '2' }]).errors['axis-1-param']).toContain('already');
    expect(validateAxes(study, [{ name: 'mass', min: '1', max: '10', steps: '21' }, { name: 'energy', min: '1', max: '10', steps: '20' }]).errors.grid).toContain('420');
    expect(validateAxes(study, [{ name: 'mass', min: '1', max: '10', steps: '20' }, { name: 'energy', min: '1', max: '10', steps: '20' }]).errors.grid).toBeFalsy();
    expect(validateAxes(study, [{ name: 'mass', min: '1', max: '10', steps: '20' }, { name: 'energy', min: '1', max: '10', steps: '20' }]).axes).toHaveLength(2);
  });
  it('returns valid values and directional colours', () => {
    const valid = validateAxes(study, [{ name: 'mass', min: '2', max: '10', steps: '3' }]);
    expect(valid.errors).toEqual({});
    expect(valid.axes?.[0].values).toEqual([2, 6, 10]);
    expect(colourFor(2, 2, 10, 'minimize')).not.toBe(colourFor(10, 2, 10, 'minimize'));
    expect(colourFor(2, 2, 10, 'minimize')).toBe(colourFor(10, 2, 10, 'maximize'));
  });
  it('maps heatmap rows and columns and nulls failed points', () => {
    const result = { status: 'completed', metric: 'lap_time_s', axes: [{ name: 'mass', unit: 'kg', values: [1, 2, 3] }, { name: 'energy', unit: 'J', values: [10, 20] }], best: null, points: [
      { index: 0, parameters: {}, run_id: 'a', status: 'completed' as const, metric_value: 4 },
      { index: 1, parameters: {}, run_id: 'b', status: 'failed' as const, metric_value: null },
      { index: 2, parameters: {}, run_id: 'c', status: 'completed' as const, metric_value: 6 },
      { index: 3, parameters: {}, run_id: 'd', status: 'completed' as const, metric_value: Number.NaN },
      { index: 4, parameters: {}, run_id: 'e', status: 'completed' as const, metric_value: 8 },
      { index: 5, parameters: {}, run_id: 'f', status: 'completed' as const, metric_value: 9 },
    ] };
    expect(heatmapCells(result).map(({ row, col, value }) => ({ row, col, value }))).toEqual([
      { row: 0, col: 0, value: 4 },
      { row: 1, col: 0, value: null },
      { row: 0, col: 1, value: 6 },
      { row: 1, col: 1, value: null },
      { row: 0, col: 2, value: 8 },
      { row: 1, col: 2, value: 9 },
    ]);
  });
});
