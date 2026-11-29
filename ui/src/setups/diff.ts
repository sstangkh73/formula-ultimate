import type { Setup, Study } from '../api/types';

export interface DiffRow {
  name: string;
  label: string;
  unit: string;
  a: number | null;
  b: number | null;
  delta: number | null;
  changed: boolean;
}

function finiteOrNull(value: number | undefined): number | null {
  return typeof value === 'number' && Number.isFinite(value) ? value : null;
}

export function diffParameters(study: Study, a: Record<string, number>, b: Record<string, number>): DiffRow[] {
  return study.parameters.map((parameter) => {
    const valueA = finiteOrNull(a[parameter.name]);
    const valueB = finiteOrNull(b[parameter.name]);
    return {
      name: parameter.name,
      label: parameter.label,
      unit: parameter.unit,
      a: valueA,
      b: valueB,
      delta: valueA !== null && valueB !== null ? valueB - valueA : null,
      changed: valueA !== valueB,
    };
  });
}

export function setupsForStudy(setups: Setup[], studyId: string): Setup[] {
  return setups.filter((setup) => setup.study_id === studyId);
}
