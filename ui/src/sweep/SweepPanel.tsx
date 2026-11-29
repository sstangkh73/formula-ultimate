import { useEffect, useMemo, useRef, useState } from 'react';
import type { Study } from '../api/types';
import { defaultAxis, MAX_SWEEP_POINTS, validateAxes, type AxisDraft } from './grid';

interface SweepPanelProps {
  study?: Study;
  baseValues: Record<string, number>;
  baseValid: boolean;
  dimensions: 1 | 2;
  onDimensionsChange: (dimensions: 1 | 2) => void;
  busy: boolean;
  onStart: (axes: { name: string; values: number[] }[]) => void;
}

export function SweepPanel({ study, baseValues, baseValid, dimensions, onDimensionsChange, busy, onStart }: SweepPanelProps) {
  const [drafts, setDrafts] = useState<AxisDraft[]>([]);
  const baseValuesRef = useRef(baseValues);
  baseValuesRef.current = baseValues;
  const availableDimensions = study && study.parameters.length > 1 ? 2 : 1;
  const steps = dimensions === 1 ? 5 : 4;

  useEffect(() => {
    const next = study?.parameters
      .slice(0, dimensions)
      .map((parameter) => defaultAxis(parameter, baseValuesRef.current[parameter.name], steps)) ?? [];
    setDrafts(next);
  }, [dimensions, study?.study_id]);

  useEffect(() => {
    if (study && dimensions === 2 && availableDimensions < 2) onDimensionsChange(1);
  }, [availableDimensions, dimensions, onDimensionsChange, study]);

  const validation = useMemo(() => study ? validateAxes(study, drafts) : { axes: null, errors: {} }, [drafts, study]);
  const gridSize = drafts.reduce((product, axis) => product * (Number.isInteger(Number(axis.steps)) ? Number(axis.steps) : 0), 1);
  const updateAxis = (index: number, next: Partial<AxisDraft>) => setDrafts((current) => current.map((axis, axisIndex) => axisIndex === index ? { ...axis, ...next } : axis));
  const selectParameter = (index: number, name: string) => {
    const parameter = study?.parameters.find((item) => item.name === name);
    if (!parameter) return;
    updateAxis(index, defaultAxis(parameter, baseValuesRef.current[name], steps));
  };

  return (
    <section className="fu-sweep-panel" data-testid="sweep-panel">
      <h2>Sweep (primary metric)</h2>
      <label htmlFor="sweep-dimensions">Dimensions</label>
      <select id="sweep-dimensions" data-testid="sweep-dimensions" value={dimensions} onChange={(event) => onDimensionsChange(Number(event.target.value) as 1 | 2)}>
        <option value="1">1D</option>
        <option value="2" disabled={availableDimensions < 2}>2D</option>
      </select>
      {drafts.map((axis, index) => {
        const spec = study?.parameters.find((parameter) => parameter.name === axis.name);
        return (
          <div className="fu-sweep-axis" key={index}>
            <h3>Axis {index + 1}</h3>
            <select data-testid={`sweep-axis-${index}-param`} value={axis.name} onChange={(event) => selectParameter(index, event.target.value)}>
              {study?.parameters.map((parameter) => <option key={parameter.name} value={parameter.name}>{parameter.label} ({parameter.unit})</option>)}
            </select>
            {validation.errors[`axis-${index}-param`] && <span className="fu-param-error" data-testid={`sweep-error-axis-${index}-param`}>{validation.errors[`axis-${index}-param`]}</span>}
            <div className="fu-sweep-field">
              <label htmlFor={`sweep-axis-${index}-min`}>Min ({spec?.unit ?? ''})</label>
              <div className="fu-sweep-input">
                <input id={`sweep-axis-${index}-min`} data-testid={`sweep-axis-${index}-min`} value={axis.min} onChange={(event) => updateAxis(index, { min: event.target.value })} />
                <span data-testid={`sweep-axis-${index}-unit`}>unit: {spec?.unit ?? ''}</span>
              </div>
              {validation.errors[`axis-${index}-min`] && <span className="fu-param-error" data-testid={`sweep-error-axis-${index}-min`}>{validation.errors[`axis-${index}-min`]}</span>}
            </div>
            <div className="fu-sweep-field">
              <label htmlFor={`sweep-axis-${index}-max`}>Max ({spec?.unit ?? ''})</label>
              <div className="fu-sweep-input">
                <input id={`sweep-axis-${index}-max`} data-testid={`sweep-axis-${index}-max`} value={axis.max} onChange={(event) => updateAxis(index, { max: event.target.value })} />
                <span>unit: {spec?.unit ?? ''}</span>
              </div>
              {validation.errors[`axis-${index}-max`] && <span className="fu-param-error" data-testid={`sweep-error-axis-${index}-max`}>{validation.errors[`axis-${index}-max`]}</span>}
            </div>
            <div className="fu-sweep-field">
              <label htmlFor={`sweep-axis-${index}-steps`}>Steps</label>
              <input id={`sweep-axis-${index}-steps`} data-testid={`sweep-axis-${index}-steps`} value={axis.steps} onChange={(event) => updateAxis(index, { steps: event.target.value })} />
              {validation.errors[`axis-${index}-steps`] && <span className="fu-param-error" data-testid={`sweep-error-axis-${index}-steps`}>{validation.errors[`axis-${index}-steps`]}</span>}
            </div>
          </div>
        );
      })}
      {validation.errors.grid && <div className="fu-param-error" data-testid="sweep-error-grid">{validation.errors.grid}</div>}
      <div data-testid="sweep-size">{gridSize > 0 ? gridSize : '—'} points</div>
      {!baseValid && <p className="fu-param-error">Fix the parameter errors first</p>}
      <button type="button" data-testid="sweep-start" onClick={() => validation.axes && onStart(validation.axes)} disabled={!study || !baseValid || busy || Object.keys(validation.errors).length > 0}>Start sweep</button>
      <p className="fu-sweep-note">Each point is a separate Level-0 run on the API; sweep runs are not added to the run history.</p>
    </section>
  );
}
