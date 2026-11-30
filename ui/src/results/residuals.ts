import type { RunRecord } from '../api/types';

export const DISPLAY_TOLERANCE: Record<string, number> = { J: 1.0, m: 1e-3, rad: 1e-6, '1': 1e-6 };
export type ResidualState = 'not_applicable' | 'non_finite' | 'out_of_tolerance' | 'within';
export interface ResidualRow { name: string; source: 'residuals' | 'metrics'; unit: string; value: number | null; count?: number; tolerance: number; state: ResidualState }

export function residualUnit(name: string): string {
  if (name.endsWith('_j')) return 'J';
  if (name.endsWith('_m')) return 'm';
  if (name.endsWith('_rad')) return 'rad';
  return '1';
}

function stateFor(value: unknown, tolerance: number): ResidualState {
  if (value === null || value === undefined) return 'not_applicable';
  if (typeof value !== 'number' || !Number.isFinite(value)) return 'non_finite';
  return Math.abs(value) > tolerance ? 'out_of_tolerance' : 'within';
}

export function collectResiduals(record: RunRecord): ResidualRow[] {
  const rows: ResidualRow[] = [];
  const add = (name: string, source: ResidualRow['source'], raw: unknown) => {
    const unit = residualUnit(name);
    if (Array.isArray(raw)) {
      // A list (for example one residual per lap) is judged by its worst element.
      const finite = raw.every((item) => typeof item === 'number' && Number.isFinite(item));
      const worst = finite && raw.length
        ? raw.reduce((a: number, b: number) => (Math.abs(b) > Math.abs(a) ? b : a)) : null;
      const state = finite ? stateFor(worst, DISPLAY_TOLERANCE[unit]) : 'non_finite';
      rows.push({ name, source, unit, value: worst, count: raw.length, tolerance: DISPLAY_TOLERANCE[unit], state });
      return;
    }
    rows.push({ name, source, unit, value: typeof raw === 'number' && Number.isFinite(raw) ? raw : raw === null || raw === undefined ? null : Number(raw), tolerance: DISPLAY_TOLERANCE[unit], state: stateFor(raw, DISPLAY_TOLERANCE[unit]) });
  };
  if (record.residuals && typeof record.residuals === 'object' && !Array.isArray(record.residuals)) Object.entries(record.residuals).forEach(([name, value]) => add(name, 'residuals', value));
  if (record.metrics && typeof record.metrics === 'object') Object.entries(record.metrics).forEach(([name, value]) => {
    if (name.toLowerCase().includes('residual') && !rows.some((row) => row.name === name)) add(name, 'metrics', value);
  });
  return rows;
}
