import type { RunRecord } from '../api/types';

export function ReplayPanel({ record }: { record: RunRecord | null }) {
  if (!record) {
    return <div>Replay metadata (seed, model version, result SHA-256) appears here after a run.</div>;
  }
  const values: Array<[string, unknown]> = [
    ['run_id', record.run_id],
    ['study_id', record.study_id],
    ['status', record.status],
    ['outcome', record.outcome],
    ['seed', record.seed],
    ['claim_level', record.claim_level],
    ...Object.entries(record.replay ?? {}),
    ['result_sha256', record.result_sha256 ?? '—'],
  ];
  return (
    <div>
      <dl data-testid="replay-meta">
        {values.map(([name, value]) => (
          <div key={name}>
            <dt>{name}</dt>
            <dd
              className={name === 'result_sha256' ? 'fu-num fu-replay-hash' : ''}
              data-testid={name === 'result_sha256' ? 'replay-sha256' : undefined}
            >
              {value === undefined ? '—' : typeof value === 'object' ? JSON.stringify(value) : String(value)}
            </dd>
          </div>
        ))}
      </dl>
      {record.error && <div role="alert">{record.error}</div>}
    </div>
  );
}
