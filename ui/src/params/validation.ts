import type { ParameterSpec, Study } from '../api/types';

export function parseParameterValue(text: string, spec: ParameterSpec): { value: number | null; error: string | null } {
  const trimmed = text.trim();
  const value = Number(trimmed);
  if (!trimmed || !Number.isFinite(value)) {
    return { value: null, error: `${spec.label}: enter a number` };
  }
  if (value < spec.minimum || value > spec.maximum) {
    return { value: null, error: `${spec.label} must be between ${spec.minimum} and ${spec.maximum} ${spec.unit}` };
  }
  return { value, error: null };
}

export function defaultDraft(study: Study): Record<string, string> {
  return Object.fromEntries(study.parameters.map((parameter) => [parameter.name, String(parameter.default)]));
}

export function parseSeed(text: string): { value: number | null; error: string | null } {
  const trimmed = text.trim();
  const value = Number(trimmed);
  if (!trimmed || !Number.isInteger(value) || value < 0 || value > 2 ** 31 - 1) {
    return { value: null, error: 'Seed must be a whole number ≥ 0' };
  }
  return { value, error: null };
}
