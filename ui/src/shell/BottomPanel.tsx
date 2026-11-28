import { useState } from 'react';
import type { RunRecord } from '../api/types';
import { lapMarkers } from '../results/telemetry';
import { ReplayPanel } from '../results/ReplayPanel';
import { ResidualsPanel } from '../results/ResidualsPanel';
import { TelemetryChart } from '../results/TelemetryChart';
import type { TelemetryState } from './Shell';

const tabs = [
  { id: 'telemetry', label: 'Telemetry', text: 'No telemetry yet. Run a study.' },
  { id: 'residuals', label: 'Residuals', text: 'Conservation residuals appear here after a run.' },
  { id: 'console', label: 'Console', text: '' },
  {
    id: 'replay',
    label: 'Replay',
    text: 'Replay metadata (seed, model version, result SHA-256) appears here after a run.',
  },
];

interface BottomPanelProps {
  logs: string[];
  record?: RunRecord | null;
  telemetry?: TelemetryState;
}

function TelemetryTab({ record, telemetry }: { record: RunRecord | null; telemetry?: TelemetryState }) {
  if (!record) return <>No telemetry yet. Run a study.</>;
  if (telemetry?.state === 'loading') return <>Loading telemetry…</>;
  if (telemetry?.state === 'error') {
    return <div data-testid="telemetry-error" role="alert">{telemetry.error}</div>;
  }
  if (telemetry?.state === 'unavailable') {
    return <>No telemetry: run {record.status}: {telemetry.error}</>;
  }
  if (!telemetry?.telemetry) return <>No telemetry yet. Run a study.</>;
  return (
    <>
      <div className="fu-result-caption">{record.run_id} · Level-0</div>
      <TelemetryChart
        key={record.run_id}
        telemetry={telemetry.telemetry}
        markers={lapMarkers(telemetry.telemetry)}
      />
    </>
  );
}

export function BottomPanel({ logs, record = null, telemetry }: BottomPanelProps) {
  const [active, setActive] = useState('telemetry');
  const tab = tabs.find((item) => item.id === active)!;

  return (
    <section className="fu-bottom-panel" data-testid="bottom-panel">
      <div className="fu-tab-list" role="tablist">
        {tabs.map((item) => (
          <button
            type="button"
            role="tab"
            id={`tab-${item.id}`}
            data-testid={`tab-${item.id}`}
            aria-selected={active === item.id}
            onClick={() => setActive(item.id)}
            key={item.id}
          >
            {item.label}
          </button>
        ))}
      </div>
      <div role="tabpanel" aria-labelledby={`tab-${tab.id}`}>
        {active === 'console' && (logs.length
          ? logs.map((line, index) => (
              <div key={`${line}-${index}`} className="fu-console-line">
                {line}
              </div>
            ))
          : 'Console is ready.')}
        {active === 'telemetry' && <TelemetryTab record={record} telemetry={telemetry} />}
        {active === 'residuals' && <ResidualsPanel record={record} />}
        {active === 'replay' && <ReplayPanel record={record} />}
      </div>
    </section>
  );
}
