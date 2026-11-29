import type { Study, SweepResult as SweepResultData } from '../api/types';
import { formatValue, valueRange } from '../results/telemetry';
import { colourFor, heatmapCells } from './grid';

interface SweepResultProps {
  result: SweepResultData | null;
  error: string | null;
  loading: boolean;
  study?: Study;
  onClose: () => void;
}

const terminal = (status: string) => status === 'completed' || status === 'failed' || status === 'invalid';
const metricLabel = (study: Study | undefined, metric: string) => study?.metrics.find((item) => item.name === metric)?.label ?? metric;
const metricUnit = (study: Study | undefined, result: SweepResultData) => result.metric_unit ?? study?.metrics.find((item) => item.name === result.metric)?.unit ?? '';

export function SweepResult({ result, error, loading, study, onClose }: SweepResultProps) {
  const unit = result ? metricUnit(study, result) : '';
  const points = result?.points ?? [];
  const done = points.filter((point) => terminal(point.status)).length;
  const failed = points.filter((point) => point.status === 'failed' || point.status === 'invalid').length;
  const axes = result?.axes ?? [];
  const direction = result?.direction ?? study?.metrics.find((item) => item.name === result?.metric)?.direction ?? 'minimize';
  const finiteMetrics = points.map((point) => point.metric_value).filter((value): value is number => typeof value === 'number' && Number.isFinite(value));
  const [metricMin, metricMax] = valueRange(finiteMetrics);
  const bestIndex = result?.best?.index;

  return (
    <section className="fu-sweep-result" data-testid="sweep-result">
      <header className="fu-sweep-result-header">
        <div>
          <h2>{result ? metricLabel(study, result.metric) : 'Sweep result'}</h2>
          {result && <span>{unit}</span>}
        </div>
        <div className="fu-sweep-status">
          <span className="fu-claim">{result?.claim_level ?? 'Level-0'}</span>
          <span data-testid="sweep-status">
            {result ? `${result.status} · ${done}/${result.point_count ?? points.length} points done` : loading ? 'starting' : 'no result'}
          </span>
          {failed > 0 && <span>{failed} failed</span>}
        </div>
        <button type="button" data-testid="sweep-close" onClick={onClose}>Close</button>
      </header>
      {error && <div role="alert" className="fu-api-error">{error}</div>}
      {loading && !result && <p>Starting sweep…</p>}
      {result && axes.length === 1 && <LineChart result={result} unit={unit} bestIndex={bestIndex} />}
      {result && axes.length >= 2 && <Heatmap result={result} unit={unit} direction={direction} min={metricMin} max={metricMax} bestIndex={bestIndex} />}
      {result && <BestBlock result={result} study={study} unit={unit} />}
      {result && <SweepTable result={result} study={study} unit={unit} />}
    </section>
  );
}

function LineChart({ result, unit, bestIndex }: { result: SweepResultData; unit: string; bestIndex?: number }) {
  const axis = result.axes?.[0];
  const values = result.points.map((point) => point.metric_value);
  const [min, max] = valueRange(values);
  const xValues = axis?.values ?? result.points.map((point) => point.parameters[Object.keys(point.parameters)[0]] ?? 0);
  const xMin = xValues.length ? Math.min(...xValues) : 0;
  const xMax = xValues.length ? Math.max(...xValues) : 1;
  const xSpan = xMax - xMin || 1;
  const ySpan = max - min || 1;
  const pointPosition = (index: number, value: number | null) => ({
    x: 70 + ((xValues[index] - xMin) / xSpan) * 530,
    y: 250 - (((value ?? min) - min) / ySpan) * 190,
  });
  let path = '';
  result.points.forEach((point, index) => {
    if (point.metric_value === null || !Number.isFinite(point.metric_value) || point.status !== 'completed') return;
    const position = pointPosition(index, point.metric_value);
    const previous = result.points[index - 1];
    const connected = previous && previous.status === 'completed' && previous.metric_value !== null && Number.isFinite(previous.metric_value);
    path += `${connected ? 'L' : 'M'} ${position.x.toFixed(2)} ${position.y.toFixed(2)} `;
  });

  return (
    <svg data-testid="sweep-line" viewBox="0 0 640 320" role="img" aria-label="Sweep line chart">
      <line x1="70" y1="250" x2="600" y2="250" stroke="var(--fu-border)" />
      <line x1="70" y1="60" x2="70" y2="250" stroke="var(--fu-border)" />
      <text x="70" y="275">{formatValue(xMin)} {axis?.unit}</text>
      <text x="600" y="275" textAnchor="end">{formatValue(xMax)} {axis?.unit}</text>
      <text x="62" y="65" textAnchor="end">{formatValue(max)} {unit}</text>
      <text x="62" y="250" textAnchor="end">{formatValue(min)} {unit}</text>
      <path d={path} fill="none" stroke="var(--fu-accent)" strokeWidth="2" />
      {result.points.map((point, index) => {
        const position = pointPosition(index, point.metric_value);
        const hasValue = point.status === 'completed' && typeof point.metric_value === 'number' && Number.isFinite(point.metric_value);
        if (!hasValue) {
          return <text key={point.run_id} data-testid="sweep-missing" className="fu-sweep-missing" x={position.x} y="250">×</text>;
        }
        return (
          <circle key={point.run_id} className={index === bestIndex ? 'fu-sweep-best' : undefined} data-testid="sweep-point" data-best={index === bestIndex ? 'true' : undefined} cx={position.x} cy={position.y} r="5">
            <title>{formatValue(xValues[index])} {axis?.unit}: {formatValue(point.metric_value)} {unit}</title>
          </circle>
        );
      })}
      <text x="335" y="310" textAnchor="middle">{axis?.name} ({axis?.unit})</text>
      <text transform="translate(15 155) rotate(-90)" textAnchor="middle">{result.metric} ({unit})</text>
    </svg>
  );
}

function Heatmap({ result, unit, direction, min, max, bestIndex }: { result: SweepResultData; unit: string; direction: 'minimize' | 'maximize'; min: number; max: number; bestIndex?: number }) {
  const axis0 = result.axes?.[0];
  const axis1 = result.axes?.[1];
  const columns = axis0?.values.length ?? 1;
  const rows = axis1?.values.length ?? 1;
  const cellWidth = 500 / columns;
  const cellHeight = 220 / rows;

  return (
    <div className="fu-sweep-heatmap-wrap">
      <svg data-testid="sweep-heatmap" viewBox="0 0 640 360" role="img" aria-label="Sweep heatmap">
        <text x="310" y="350" textAnchor="middle">{axis0?.name} ({axis0?.unit})</text>
        <text transform="translate(15 150) rotate(-90)" textAnchor="middle">{axis1?.name} ({axis1?.unit})</text>
        {heatmapCells(result).map((cell) => {
          const point = result.points[cell.index];
          const x = 80 + cell.col * cellWidth;
          const y = 30 + (rows - 1 - cell.row) * cellHeight;
          const title = cell.value === null
            ? `${point?.error ?? cell.status}`
            : `${formatValue(axis0?.values[cell.col])} ${axis0?.unit}, ${formatValue(axis1?.values[cell.row])} ${axis1?.unit}: ${formatValue(cell.value)} ${unit}`;
          return (
            <rect key={cell.run_id} data-testid="sweep-cell" data-best={cell.index === bestIndex ? 'true' : undefined} className={cell.value === null ? 'fu-sweep-cell-missing' : undefined} x={x} y={y} width={cellWidth - 2} height={cellHeight - 2} fill={cell.value === null ? 'var(--fu-border)' : colourFor(cell.value, min, max, direction)} stroke={cell.index === bestIndex ? 'var(--fu-warning)' : 'none'} strokeWidth="3">
              <title>{title}</title>
            </rect>
          );
        })}
        <text x="80" y="20">{formatValue(min)} {unit}</text>
        <text x="580" y="20" textAnchor="end">{formatValue(max)} {unit}</text>
        <text x="330" y="20" className="fu-sweep-legend">{direction === 'minimize' ? 'low is better' : 'high is better'}</text>
      </svg>
      <div data-testid="sweep-legend" className="fu-sweep-legend">{formatValue(min)} {unit} · {direction === 'minimize' ? 'low is better' : 'high is better'} · {formatValue(max)} {unit}</div>
    </div>
  );
}

function BestBlock({ result, study, unit }: { result: SweepResultData; study?: Study; unit: string }) {
  return (
    <section className="fu-sweep-best" data-testid="sweep-best">
      <h3>Best point</h3>
      {result.best ? (
        <>
          <div className="fu-num">{formatValue(result.best.metric_value)} {unit}</div>
          <dl>
            {Object.entries(result.best.parameters).map(([name, value]) => {
              const parameter = study?.parameters.find((item) => item.name === name);
              return <div key={name}><dt>{parameter?.label ?? name}</dt><dd className="fu-num">{formatValue(value)} {parameter?.unit ?? ''}</dd></div>;
            })}
          </dl>
        </>
      ) : <div>—</div>}
    </section>
  );
}

function SweepTable({ result, study, unit }: { result: SweepResultData; study?: Study; unit: string }) {
  return (
    <div className="fu-table-wrap">
      <table className="sweep-table" data-testid="sweep-table">
        <thead><tr><th>Index</th><th>Parameters</th><th>Status</th><th>Metric</th><th>Error</th></tr></thead>
        <tbody>
          {result.points.map((point, index) => (
            <tr key={point.run_id}>
              <td>{point.index ?? index}</td>
              <td>{Object.entries(point.parameters).map(([name, value]) => { const parameter = study?.parameters.find((item) => item.name === name); return `${parameter?.label ?? name}: ${formatValue(value)} ${parameter?.unit ?? ''}`; }).join(', ')}</td>
              <td>{point.status}</td>
              <td className="fu-num">{point.metric_value === null ? '—' : `${formatValue(point.metric_value)} ${unit}`}</td>
              <td>{point.error ?? ''}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
