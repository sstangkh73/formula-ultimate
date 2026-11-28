interface StatusBarProps {
  studyId: string;
  claim: string;
}

export function StatusBar({ studyId, claim }: StatusBarProps) {
  return (
    <footer className="fu-status-bar" data-testid="status-bar">
      <span>
        Run status: <strong data-testid="run-status">idle</strong>
      </span>
      <span>
        Study: <b className="fu-num">{studyId || '—'}</b>
      </span>
      <span>{claim}</span>
    </footer>
  );
}
