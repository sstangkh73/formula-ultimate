interface StatusBarProps {
  studyId: string;
  claim: string;
  statusText: string;
  activeRunId: string | null;
  runs: Array<{ run_id: string; error?: string | null }>;
}

export function StatusBar({ studyId, claim, statusText, activeRunId, runs }: StatusBarProps) {
  const lastRun = runs[runs.length - 1];
  const runId = activeRunId ?? lastRun?.run_id;
  return (
    <footer className="fu-status-bar" data-testid="status-bar">
      <span>
        Run status: <strong data-testid="run-status">{statusText}</strong>
      </span>
      <span>Run: <b className="fu-num">{runId ?? '—'}</b>{lastRun?.error && <span className="fu-run-error" title={lastRun.error}> {lastRun.error}</span>}</span>
      <span>
        Study: <b className="fu-num">{studyId || '—'}</b>
      </span>
      <span>{claim}</span>
    </footer>
  );
}
