import { useEffect, useRef, useState } from 'react';
import type { CompareResult, Telemetry } from '../api/types';
import { isTerminal } from '../api/types';
import { formatValue } from './telemetry';
import { overlayChannels, overlayPaths } from './overlay';

interface ComparePanelProps {
  runs: Array<{ run_id: string; study_id: string; status: string }>;
  compareRuns?: (ids: string[]) => Promise<CompareResult>;
  getTelemetry?: (id: string) => Promise<Telemetry>;
  log?: (message: string) => void;
}

type CompareRows = CompareResult['metrics'];

const COLORS = ['#69b7ff', '#ff9f68', '#82d173', '#d49aff', '#f6d365', '#ff6b8a', '#54d6c7', '#c5d86d', '#a8b5ff', '#ffcb8e'];
const MAX_COMPARE = 10;

function RowsTable({ testId, caption, firstHeader, ids, rows, rowTestId, primary }: {
  testId: string;
  caption: string;
  firstHeader: string;
  ids: string[];
  rows: Array<[string, CompareRows[string]]>;
  rowTestId: string;
  primary?: string;
}) {
  return (
    <table data-testid={testId}>
      <caption>{caption}</caption>
      <thead>
        <tr>
          <th>{firstHeader}</th>
          <th>Unit</th>
          {ids.map((id) => <th key={id}>{id.slice(0, 8)}</th>)}
          {ids.slice(1).map((id) => <th key={`${id}-delta`}>Δ {id.slice(0, 8)}</th>)}
        </tr>
      </thead>
      <tbody>
        {rows.map(([name, row]) => (
          <tr data-testid={`${rowTestId}-${name}`} className={name === primary ? 'is-primary' : undefined} key={name}>
            <td>{name}</td>
            <td>{row.unit}</td>
            {ids.map((id, index) => <td className="fu-num" key={`${id}-value`}>{formatValue(row.values[index])}</td>)}
            {ids.slice(1).map((id, index) => <td className="fu-num" key={`${id}-delta`}>{formatValue(row.delta_from_first[index + 1])}</td>)}
          </tr>
        ))}
      </tbody>
    </table>
  );
}

export function ComparePanel({ runs, compareRuns, getTelemetry, log = () => undefined }: ComparePanelProps) {
  const terminalRuns = runs.filter((run) => isTerminal(run.status));
  const [selected, setSelected] = useState<string[]>([]);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<CompareResult | null>(null);
  // Run ids in the order the last successful comparison returned them; table columns follow these, not the live ticks.
  const [comparedIds, setComparedIds] = useState<string[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [overlayErrors, setOverlayErrors] = useState<string[]>([]);
  const [telemetries, setTelemetries] = useState<Record<string, Telemetry>>({});
  const requestRef = useRef(0);
  const [channel, setChannel] = useState('');
  const selectedStudy = selected.length > 0 ? terminalRuns.find((run) => run.run_id === selected[0])?.study_id : undefined;
  const loadedIds = comparedIds.filter((id) => Boolean(telemetries[id]));
  const loaded = loadedIds.map((id) => telemetries[id]);
  const channels = overlayChannels(loaded);
  const activeChannel = channels.includes(channel) ? channel : channels.includes('speed_mps') ? 'speed_mps' : channels[0] ?? '';
  const channelKey = channels.join('|');
  useEffect(() => {
    if (channels.length > 0 && activeChannel !== channel) setChannel(activeChannel);
    // channelKey stands for the channels array, which is rebuilt every render.
  },[activeChannel, channel, channelKey]);

  const toggle = (id: string) => setSelected((current) => current.includes(id) ? current.filter((value) => value !== id) : [...current, id]);
  const runCompare = async () => {
    if (!compareRuns || selected.length < 2 || selected.length > MAX_COMPARE) return;
    const requestNumber = requestRef.current + 1;
    requestRef.current = requestNumber;
    setLoading(true);
    setError(null);
    setOverlayErrors([]);
    setResult(null);
    setComparedIds([]);
    setTelemetries({});
    const requestIds = [...selected];
    try {
      const compared = await compareRuns(requestIds);
      if (requestRef.current !== requestNumber) return;
      setResult(compared);
      setComparedIds(compared.run_ids ?? requestIds);
      if (!getTelemetry) return;
      const completed = requestIds.filter((id) => terminalRuns.find((run) => run.run_id === id)?.status === 'completed');
      const loadedTelemetry: Record<string, Telemetry> = {};
      const errors: string[] = [];
      await Promise.all(completed.map(async (id) => {
        try {
          loadedTelemetry[id] = await getTelemetry(id);
        } catch (reason: unknown) {
          const message = `${id.slice(0, 8)}: ${reason instanceof Error ? reason.message : String(reason)}`;
          errors.push(message);
          log(`Compare overlay error: ${message}`);
        }
      }));
      if (requestRef.current !== requestNumber) return;
      setTelemetries(loadedTelemetry);
      setOverlayErrors(errors);
    } catch (reason: unknown) {
      const message = reason instanceof Error ? reason.message : String(reason);
      setError(message);
      log(`Compare error: ${message}`);
    } finally {
      if (requestRef.current === requestNumber) setLoading(false);
    }
  };

  const metricRows = Object.entries(result?.metrics ?? {});
  const changedParameterRows = Object.entries(result?.parameters ?? {})
    .filter(([, row]) => row.delta_from_first.some((delta) => delta === null || delta !== 0));
  const overlay = activeChannel && loaded.length > 0 ? overlayPaths(loaded, activeChannel, 600, 200) : null;
  const channelUnit = loaded[0]?.channels[activeChannel]?.unit ?? '';
  const colour = (id: string) => COLORS[comparedIds.indexOf(id) % COLORS.length];

  return (
    <section data-testid="compare-panel" className="fu-compare-panel">
      <h2>Compare runs</h2>
      <div className="fu-compare-picker">
        {terminalRuns.map((run) => {
          const checked = selected.includes(run.run_id);
          const disabled = (!checked && selected.length >= MAX_COMPARE) || (Boolean(selectedStudy) && run.study_id !== selectedStudy);
          return (
            <label key={run.run_id}>
              <input type="checkbox" data-testid={`compare-select-${run.run_id}`} checked={checked} disabled={disabled} onChange={() => toggle(run.run_id)} />
              {run.run_id.slice(0, 8)} {run.study_id} {run.status}
            </label>
          );
        })}
      </div>
      <button type="button" data-testid="compare-run" disabled={selected.length < 2 || selected.length > MAX_COMPARE || !compareRuns || loading} onClick={() => void runCompare()}>
        Compare
      </button>
      {!compareRuns && <span>Compare API not available</span>}
      {error && <div role="alert" data-testid="compare-error">{error}</div>}
      {overlayErrors.length > 0 && <div role="alert" data-testid="compare-overlay-error">{overlayErrors.join('; ')}</div>}
      {result && (
        <>
          <RowsTable
            testId="compare-table"
            caption={`${result.claim_level ?? 'Level-0'} — Level-0 comparison, not validated`}
            firstHeader="Metric"
            ids={comparedIds}
            rows={metricRows}
            rowTestId="compare-row"
            primary={result.primary_metric}
          />
          {changedParameterRows.length > 0 && (
            <RowsTable
              testId="compare-parameters"
              caption="Changed parameters"
              firstHeader="Parameter"
              ids={comparedIds}
              rows={changedParameterRows}
              rowTestId="compare-parameter-row"
            />
          )}
        </>
      )}
      {loaded.length > 0 && (
        <div className="fu-compare-overlay">
          <select data-testid="compare-channel" value={activeChannel} onChange={(event) => setChannel(event.target.value)}>
            {channels.map((name) => <option key={name} value={name}>{name}</option>)}
          </select>
          {overlay && (
            <>
              <svg data-testid="compare-overlay" viewBox="0 0 600 200">
                {overlay.paths.map((path, index) => path
                  ? <path data-testid="compare-overlay-path" key={loadedIds[index]} d={path} stroke={colour(loadedIds[index])} fill="none" />
                  : null)}
              </svg>
              <div className="fu-compare-legend">
                {loadedIds.map((id) => <span key={id} style={{ color: colour(id) }}>{id.slice(0, 8)}</span>)}
              </div>
              <div className="fu-num">
                time_s: {formatValue(overlay.xRange[0])}–{formatValue(overlay.xRange[1])} s; {activeChannel}: {formatValue(overlay.yRange[0])}–{formatValue(overlay.yRange[1])} {channelUnit}
              </div>
            </>
          )}
        </div>
      )}
    </section>
  );
}
