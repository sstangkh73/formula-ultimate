import type { AssistantResponse, RunRecord, Study } from '../api/types';

interface Props { study?: Study; resultRun?: RunRecord; response: AssistantResponse | null; explainedRunId: string | null; error: string | null; busy: boolean; onExplain: () => void; onApply: (parameter: string, value: number) => void }
export function AssistantPanel({ study, resultRun, response, explainedRunId, error, busy, onExplain, onApply }: Props) {
  return <section className="fu-assistant-panel" data-testid="assistant-panel">
    <h2>Assistant</h2>
    <button type="button" data-testid="assistant-explain" disabled={!resultRun || busy} onClick={onExplain}>Explain latest run</button>
    {resultRun && <p data-testid="assistant-run">Latest run: {resultRun.run_id}</p>}
    {error && <div role="alert" data-testid="assistant-error">{error}</div>}
    {response && <div className="fu-assistant-reply"><div data-testid="assistant-provider">Provider: {response.provider}{response.model !== null && response.model !== undefined ? ` · Model: ${response.model}` : ''}</div>{explainedRunId && <div data-testid="assistant-explained-run">Explains run: {explainedRunId}</div>}<p data-testid="assistant-text">{response.text}</p>{response.evidence_note && <p data-testid="assistant-evidence">{response.evidence_note}</p>}{response.suggestions.map((suggestion, index) => <article data-testid="assistant-suggestion" key={`${suggestion.parameter}-${index}`}><strong>{study?.parameters.find((parameter) => parameter.name === suggestion.parameter)?.label ?? suggestion.parameter}</strong>: {suggestion.value} {study?.parameters.find((parameter) => parameter.name === suggestion.parameter)?.unit ?? ''}<p>{suggestion.rationale}</p><small>untested until run</small><button type="button" data-testid={`assistant-apply-${index}`} onClick={() => onApply(suggestion.parameter, suggestion.value)}>Run with this value</button></article>)}</div>}
  </section>;
}
