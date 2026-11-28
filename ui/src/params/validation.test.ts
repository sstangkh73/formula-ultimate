import { describe, expect, it } from 'vitest';
import type { ParameterSpec } from '../api/types';
import { parseParameterValue, parseSeed } from './validation';

const spec: ParameterSpec = { name: 'mass_kg', label: 'Mass', unit: 'kg', default: 800, minimum: 1, maximum: 1000, group: 'vehicle', description: 'Total mass' };

describe('parameter validation', () => {
  it('parses valid numbers and rejects non-numbers', () => {
    expect(parseParameterValue(' 12.5 ', spec)).toEqual({ value: 12.5, error: null });
    expect(parseParameterValue('', spec).error).toBe('Mass: enter a number');
    expect(parseParameterValue('Infinity', spec).error).toBe('Mass: enter a number');
  });

  it('reports bounds without clamping', () => {
    const result = parseParameterValue('1e30', spec);
    expect(result.value).toBeNull();
    expect(result.error).toBe('Mass must be between 1 and 1000 kg');
  });

  it('validates non-negative integer seeds', () => {
    expect(parseSeed('42')).toEqual({ value: 42, error: null });
    expect(parseSeed('1.5').error).toBe('Seed must be a whole number ≥ 0');
    expect(parseSeed('-1').error).toBe('Seed must be a whole number ≥ 0');
    expect(parseSeed(String(2 ** 31)).error).toBe('Seed must be a whole number ≥ 0');
  });
});
