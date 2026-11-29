import { useEffect, useMemo, useRef, useState } from 'react';
import type { OptimizationResult, Study } from '../api/types';
import { defaultVariable, validateOptimizer, type OptimizerVariableDraft } from './optimizer';

interface Props {
  study?: Study;
  baseValues: Record<string, number>;
  baseValid: boolean;
  result: OptimizationResult | null;
  error: string | null;
  busy: boolean;
  onStart: (variables: { name: string; minimum: number; maximum: number }[], budget: number) => void;
  onApplyBest: (parameters: Record<string, number>) => void;
}

export function OptimizerPanel({ study, baseValues, baseValid, result, error, busy, onStart, onApplyBest }: Props) {
  const [drafts, setDrafts] = useState<OptimizerVariableDraft[]>([]);
  const [budgetText, setBudgetText] = useState('6');
  const baseValuesRef = useRef(baseValues);
  baseValuesRef.current = baseValues;
  useEffect(() => {
    setDrafts(study ? [defaultVariable(study, baseValuesRef.current)] : []);
    setBudgetText('6');
  }, [study?.study_id]);
  const validation = useMemo(() => validateOptimizer(study, drafts, budgetText, baseValid), [baseValid, budgetText, drafts, study]);
  const update = (index: number, next: Partial<OptimizerVariableDraft>) => setDrafts((current) => current.map((item, itemIndex) => itemIndex === index ? { ...item, ...next } : item));
  const select = (index: number, name: string) => setDrafts((current) => current.map((item, itemIndex) => itemIndex === index ? defaultVariable(study!, baseValues, name) : item));
  const add = () => {
    if (!study || drafts.length >= 8) return;
    const next = study.parameters.find((parameter) => !drafts.some((item) => item.name === parameter.name));
    if (next) setDrafts((current) => [...current, defaultVariable(study, baseValues, next.name)]);
  };
  const running = busy || result?.status === 'queued' || result?.status === 'running';
  return <section className="fu-optimizer-panel" data-testid="optimizer-panel">
    <h2>AI Tune</h2>
    {drafts.map((draft, index) => {
      const spec = study?.parameters.find((parameter) => parameter.name === draft.name);
      return <div className="fu-optimizer-variable" key={index}>
        <div className="fu-optimizer-variable-header"><h3>Variable {index + 1}</h3>{drafts.length > 1 && <button type="button" data-testid={`optimizer-remove-var-${index}`} onClick={() => setDrafts((current) => current.filter((_, itemIndex) => itemIndex !== index))}>Remove</button>}</div>
        <select data-testid={`optimizer-var-${index}-param`} value={draft.name} onChange={(event) => select(index, event.target.value)}>
          {study?.parameters.map((parameter) => <option key={parameter.name} value={parameter.name} disabled={drafts.some((item, itemIndex) => itemIndex !== index && item.name === parameter.name)}>{parameter.label} ({parameter.unit})</option>)}
        </select>
        {validation.errors[`var-${index}-param`] && <span className="fu-param-error" data-testid={`optimizer-error-var-${index}-param`}>{validation.errors[`var-${index}-param`]}</span>}
        <label>Min ({spec?.unit ?? ''})<input data-testid={`optimizer-var-${index}-min`} value={draft.minimum} onChange={(event) => update(index, { minimum: event.target.value })} /></label>
        {validation.errors[`var-${index}-min`] && <span className="fu-param-error" data-testid={`optimizer-error-var-${index}-min`}>{validation.errors[`var-${index}-min`]}</span>}
        <label>Max ({spec?.unit ?? ''})<input data-testid={`optimizer-var-${index}-max`} value={draft.maximum} onChange={(event) => update(index, { maximum: event.target.value })} /></label>
        {validation.errors[`var-${index}-max`] && <span className="fu-param-error" data-testid={`optimizer-error-var-${index}-max`}>{validation.errors[`var-${index}-max`]}</span>}
        {validation.errors[`var-${index}-range`] && <span className="fu-param-error" data-testid={`optimizer-error-var-${index}-range`}>{validation.errors[`var-${index}-range`]}</span>}
      </div>;
    })}
    {drafts.length < 8 && <button type="button" data-testid="optimizer-add-var" onClick={add} disabled={!study || drafts.length >= (study?.parameters.length ?? 0)}>Add variable</button>}
    <label>Budget<input data-testid="optimizer-budget" value={budgetText} onChange={(event) => setBudgetText(event.target.value)} /></label>
    {validation.errors.budget && <span className="fu-param-error" data-testid="optimizer-error-budget">{validation.errors.budget}</span>}
    <button type="button" data-testid="optimizer-start" disabled={!study || running || !validation.variables || validation.budget === null} onClick={() => validation.variables && validation.budget !== null && onStart(validation.variables, validation.budget)}>Start optimizer</button>
    {result && <div data-testid="optimizer-progress">{result.evaluations.length}/{result.budget ?? validation.budget ?? 0} evaluations · {result.status}</div>}
    {error && <div role="alert" data-testid="optimizer-error">{error}</div>}
    {result?.best && <section className="fu-optimizer-best" data-testid="optimizer-best"><h3>{result.status === 'completed' ? 'Best' : 'Best so far'}</h3><p>{result.best.metric_value === null ? 'no completed evaluation' : `${result.best.metric_value} ${result.metric_unit ?? ''}`}</p><p>{result.direction === 'minimize' ? 'minimize' : 'maximize'}</p><dl>{Object.entries(result.best.parameters).map(([name, value]) => <div key={name}><dt>{study?.parameters.find((parameter) => parameter.name === name)?.label ?? name}</dt><dd>{value} {study?.parameters.find((parameter) => parameter.name === name)?.unit ?? ''}</dd></div>)}</dl><p>Run: {result.best.run_id}</p>{result.baseline && <p data-testid="optimizer-baseline">Baseline: {result.baseline.metric_value ?? 'no completed evaluation'} · delta {result.best.metric_value === null || result.baseline.metric_value === null ? '—' : result.best.metric_value - result.baseline.metric_value}</p>}{result.status === 'completed' && <button type="button" data-testid="optimizer-apply-best" onClick={() => onApplyBest(result.best!.parameters)}>Apply best</button>}</section>}
    {result?.claim_level && <p className="fu-sweep-note">Results are {result.claim_level} model runs; they are not validated by this UI.</p>}
  </section>;
}
