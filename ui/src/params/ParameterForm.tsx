import type { Study } from '../api/types';
import { parseParameterValue, parseSeed } from './validation';

interface ParameterFormProps {
  study?: Study;
  draft: Record<string, string>;
  seed: string;
  touched: Set<string>;
  onDraftChange: (name: string, value: string) => void;
  onSeedChange: (value: string) => void;
  onTouch: (name: string) => void;
  onSeedTouch: () => void;
  onApply: () => void;
  onCancel: () => void;
}

export function ParameterForm({ study, draft, seed, touched, onDraftChange, onSeedChange, onTouch, onSeedTouch, onApply, onCancel }: ParameterFormProps) {
  const groups = new Map<string, Study['parameters']>();
  study?.parameters.forEach((parameter) => {
    const group = groups.get(parameter.group) ?? [];
    group.push(parameter);
    groups.set(parameter.group, group);
  });
  const seedResult = parseSeed(seed);

  return (
    <div className="fu-parameter-list">
      {Array.from(groups.entries()).map(([groupName, parameters]) => (
        <fieldset className="fu-parameter-group" key={groupName}>
          <legend>{groupName}</legend>
          {parameters.map((parameter) => {
            const result = parseParameterValue(draft[parameter.name] ?? '', parameter);
            const showError = touched.has(parameter.name) && result.error;
            return (
              <div className="fu-parameter" key={parameter.name}>
                <label htmlFor={`param-${parameter.name}`}>{parameter.label}</label>
                <div className="fu-parameter-input-row">
                  <input
                    id={`param-${parameter.name}`}
                    type="text"
                    inputMode="decimal"
                    data-testid={`param-${parameter.name}`}
                    className="fu-num"
                    value={draft[parameter.name] ?? ''}
                    title={`${parameter.description} (min ${parameter.minimum} max ${parameter.maximum} ${parameter.unit})`}
                    aria-invalid={showError ? 'true' : undefined}
                    onChange={(event) => onDraftChange(parameter.name, event.target.value)}
                    onBlur={() => onTouch(parameter.name)}
                  />
                  <span data-testid={`unit-${parameter.name}`}>{parameter.unit}</span>
                </div>
                {showError && <div className="fu-param-error" data-testid={`param-error-${parameter.name}`}>{result.error}</div>}
              </div>
            );
          })}
        </fieldset>
      ))}
      <div className="fu-parameter fu-seed">
        <label htmlFor="run-seed">Seed</label>
        <input
          id="run-seed"
          data-testid="run-seed"
          className="fu-num"
          type="text"
          inputMode="decimal"
          value={seed}
          aria-invalid={touched.has('seed') && seedResult.error ? 'true' : undefined}
          onChange={(event) => onSeedChange(event.target.value)}
          onBlur={onSeedTouch}
        />
        {touched.has('seed') && seedResult.error && <div className="fu-param-error" data-testid="param-error-seed">{seedResult.error}</div>}
      </div>
      <div className="fu-parameter-actions">
        <button type="button" data-testid="params-ok" onClick={onApply}>OK</button>
        <button type="button" data-testid="params-cancel" onClick={onCancel}>Cancel</button>
      </div>
    </div>
  );
}
