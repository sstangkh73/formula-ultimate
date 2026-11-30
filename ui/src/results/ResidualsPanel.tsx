import type { RunRecord } from '../api/types';
import { collectResiduals } from './residuals';
import { formatValue } from './telemetry';

export function ResidualsPanel({ record }: { record: RunRecord | null }) {
  if (!record) {
    return <div>Conservation residuals appear here after a run.</div>;
  }
  const rows = collectResiduals(record);
  return (
    <div>
      <h2>Conservation residuals</h2>
      {record.error && <div data-testid="residuals-run-error">{record.error}</div>}
      {rows.length ? (
        <div className="fu-table-wrap">
          <table data-testid="residuals-table">
            <tbody>
              {rows.map((row) => (
                <tr
                  key={row.name}
                  data-testid={`residual-row-${row.name}`}
                  data-state={row.state}
                  className={row.state === 'out_of_tolerance' || row.state === 'non_finite' ? 'fu-residual-bad' : ''}
                >
                  <td>{row.name}{row.count ? ` (largest of ${row.count})` : ''}</td>
                  <td className="fu-num">{formatValue(row.value)}</td>
                  <td>{row.unit}</td>
                  <td className="fu-num">{formatValue(row.tolerance)}</td>
                  <td>
                    {row.state === 'within' ? 'within display tolerance'
                      : row.state === 'out_of_tolerance' ? 'OUT OF TOLERANCE'
                        : row.state === 'non_finite' ? 'non-finite' : 'not applicable'}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : <div>This run reported no residuals.</div>}
      <p>Display tolerances are a workbench threshold, not a validation criterion. Level-0 result.</p>
    </div>
  );
}
