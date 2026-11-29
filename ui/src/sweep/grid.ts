import type { Direction, ParameterSpec, Study, SweepResult, SweepPoint } from '../api/types';
import { speedColour } from '../circuit/geometry';

export const MAX_SWEEP_POINTS = 400;
export const MIN_STEPS = 2;
export const MAX_STEPS = 20;

export interface AxisDraft { name: string; min: string; max: string; steps: string }
export interface HeatCell { index: number; row: number; col: number; value: number | null; status: SweepPoint['status']; run_id: string }

export function linspace(min: number, max: number, steps: number): number[] {
  if (steps <= 1) return [min];
  return Array.from({ length: steps }, (_, index) => index === steps - 1 ? max : min + ((max - min) * index) / (steps - 1));
}

export function defaultAxis(spec: ParameterSpec, current: number | undefined, steps: number): AxisDraft {
  const centre = Number.isFinite(current) ? current as number : spec.default;
  const lower = Math.min(centre * 0.8, centre * 1.2);
  const upper = Math.max(centre * 0.8, centre * 1.2);
  const min = Math.max(spec.minimum, lower);
  const max = Math.min(spec.maximum, upper);
  const [effectiveMin, effectiveMax] = min >= max ? [spec.minimum, spec.maximum] : [min, max];
  return { name: spec.name, min: String(effectiveMin), max: String(effectiveMax), steps: String(steps) };
}

export function validateAxes(study: Study, axes: AxisDraft[]): { axes: { name: string; values: number[] }[] | null; errors: Record<string, string> } {
  const errors: Record<string, string> = {};
  const selected = new Set<string>();
  const parsed: Array<{ name: string; min: number; max: number; steps: number }> = [];
  axes.forEach((axis, index) => {
    const prefix = `axis-${index}`;
    const spec = study.parameters.find((parameter) => parameter.name === axis.name);
    if (!spec) {
      errors[`${prefix}-param`] = 'Select a parameter.';
      return;
    }
    if (selected.has(axis.name)) errors[`${prefix}-param`] = 'This parameter is already used by another axis.';
    selected.add(axis.name);
    const min = Number(axis.min);
    const max = Number(axis.max);
    const steps = Number(axis.steps);
    if (!Number.isFinite(min) || min < spec.minimum || min > spec.maximum) {
      errors[`${prefix}-min`] = `Minimum must be finite and within ${spec.minimum}–${spec.maximum} ${spec.unit}.`;
    }
    if (!Number.isFinite(max) || max < spec.minimum || max > spec.maximum) {
      errors[`${prefix}-max`] = `Maximum must be finite and within ${spec.minimum}–${spec.maximum} ${spec.unit}.`;
    }
    if (Number.isFinite(min) && Number.isFinite(max) && min >= max) errors[`${prefix}-min`] = `Minimum must be less than maximum (${spec.unit}).`;
    if (!Number.isInteger(steps) || steps < MIN_STEPS || steps > MAX_STEPS) {
      errors[`${prefix}-steps`] = `Steps must be an integer from ${MIN_STEPS} to ${MAX_STEPS}.`;
    }
    if (Number.isFinite(min) && Number.isFinite(max) && Number.isInteger(steps) && steps > 0) parsed.push({ name: axis.name, min, max, steps });
  });
  const gridSize = parsed.reduce((product, axis) => product * axis.steps, 1);
  if (gridSize > MAX_SWEEP_POINTS) errors.grid = `Grid has ${gridSize} points; maximum is ${MAX_SWEEP_POINTS}.`;
  if (Object.keys(errors).length) return { axes: null, errors };
  return { axes: parsed.map((axis) => ({ name: axis.name, values: linspace(axis.min, axis.max, axis.steps) })), errors };
}

export function colourFor(value: number, min: number, max: number, direction: Direction): string {
  if (min === max) return speedColour(0.5, 0, 1);
  const normalized = Math.max(0, Math.min(1, (value - min) / (max - min)));
  return speedColour(direction === 'maximize' ? normalized : 1 - normalized, 0, 1);
}

export function heatmapCells(result: SweepResult): HeatCell[] {
  const axes = result.axes ?? [];
  const rows = axes[1]?.values.length ?? 0;
  return result.points.map((point, fallbackIndex) => {
    const index = point.index ?? fallbackIndex;
    const metric = point.metric_value;
    return {
      index,
      row: rows ? index % rows : 0,
      col: rows ? Math.floor(index / rows) : 0,
      value: point.status === 'completed' && typeof metric === 'number' && Number.isFinite(metric) ? metric : null,
      status: point.status,
      run_id: point.run_id,
    };
  });
}
