import { useState } from 'react';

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
}

export function BottomPanel({ logs }: BottomPanelProps) {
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
        {active === 'console'
          ? logs.length
            ? logs.map((line, index) => (
                <div key={`${line}-${index}`} className="fu-console-line">
                  {line}
                </div>
              ))
            : 'Console is ready.'
          : tab.text}
      </div>
    </section>
  );
}
