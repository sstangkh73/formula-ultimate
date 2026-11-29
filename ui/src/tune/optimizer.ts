import type { ParameterSpec, Study } from '../api/types';

export interface OptimizerVariableDraft {
  name: string;
  minimum: string;
  maximum: string;
}

export interface OptimizerValidation {
  variables: { name: string; minimum: number; maximum: number }[] | null;
  errors: Record<string, string>;
}

function defaultBounds(parameter: ParameterSpec, base: number): { minimum: number; maximum: number } {
  const range = parameter.maximum - parameter.minimum;
  const spread = base === 0 ? range * 0.1 : Math.abs(base) * 0.1;
  let minimum = Math.max(parameter.minimum, base - spread);
  let maximum = Math.min(parameter.maximum, base + spread);
  if (minimum >= maximum) {
    minimum = parameter.minimum;
    maximum = parameter.maximum;
  }
  return { minimum, maximum };
}

export function defaultVariable(study: Study, baseValues: Record<string, number>, name = study.parameters[0]?.name): OptimizerVariableDraft {
  const parameter = study.parameters.find((item) => item.name === name) ?? study.parameters[0];
  if (!parameter) return { name: '', minimum: '', maximum: '' };
  const bounds = defaultBounds(parameter, baseValues[parameter.name] ?? parameter.default);
  return { name: parameter.name, minimum: String(bounds.minimum), maximum: String(bounds.maximum) };
}

export function validateOptimizer(study: Study | undefined, drafts: OptimizerVariableDraft[], budgetText: string, baseValid: boolean): OptimizerValidation & { budget: number | null } {
  const errors: Record<string, string> = {};
  const variables: { name: string; minimum: number; maximum: number }[] = [];
  const seen = new Set<string>();
  if (!study) errors.study = 'Select a study';
  if (!baseValid) errors.base = 'Fix the parameter errors first';
  if (drafts.length < 1 || drafts.length > 8) errors.variables = 'Choose between 1 and 8 variables';
  drafts.forEach((draft, index) => {
    const spec = study?.parameters.find((item) => item.name === draft.name);
    if (!spec) { errors[`var-${index}-param`] = 'Choose a parameter'; return; }
    if (seen.has(spec.name)) errors[`var-${index}-param`] = 'Parameters must be unique';
    seen.add(spec.name);
    const minimum = Number(draft.minimum);
    const maximum = Number(draft.maximum);
    if (!draft.minimum.trim() || !Number.isFinite(minimum)) errors[`var-${index}-min`] = 'Enter a number';
    if (!draft.maximum.trim() || !Number.isFinite(maximum)) errors[`var-${index}-max`] = 'Enter a number';
    if (Number.isFinite(minimum) && Number.isFinite(maximum)) {
      if (minimum >= maximum) errors[`var-${index}-range`] = 'Minimum must be less than maximum';
      if (minimum < spec.minimum || minimum > spec.maximum) errors[`var-${index}-min`] = `Must be between ${spec.minimum} and ${spec.maximum} ${spec.unit}`;
      if (maximum < spec.minimum || maximum > spec.maximum) errors[`var-${index}-max`] = `Must be between ${spec.minimum} and ${spec.maximum} ${spec.unit}`;
      variables.push({ name: spec.name, minimum, maximum });
    }
  });
  const budget = Number(budgetText);
  if (!budgetText.trim() || !Number.isInteger(budget) || budget < 2 || budget > 200) errors.budget = 'Budget must be a whole number from 2 to 200';
  return { variables: Object.keys(errors).length === 0 ? variables : null, errors, budget: Number.isInteger(budget) && budget >= 2 && budget <= 200 ? budget : null };
}
