import { useEffect, useMemo, useState } from 'react';
import type { Setup, Study } from '../api/types';
import { formatValue } from '../results/telemetry';
import { diffParameters, setupsForStudy } from './diff';

interface SetupsPanelProps {
  study?: Study;
  setups: Setup[];
  loading: boolean;
  error: string | null;
  canSave: boolean;
  saving: boolean;
  onSave: (name: string) => void;
  onLoad: (setup: Setup) => void;
}

export function SetupsPanel({ study, setups, loading, error, canSave, saving, onSave, onLoad }: SetupsPanelProps) {
  const [name, setName] = useState('');
  const studySetups = useMemo(() => study ? setupsForStudy(setups, study.study_id) : [], [setups, study]);
  const [aId, setAId] = useState('');
  const [bId, setBId] = useState('');

  useEffect(() => {
    if (!studySetups.some((setup) => setup.setup_id === aId)) setAId(studySetups[0]?.setup_id ?? '');
    if (!studySetups.some((setup) => setup.setup_id === bId)) setBId(studySetups[1]?.setup_id ?? '');
  }, [aId, bId, studySetups, study?.study_id]);

  const selectedA = studySetups.find((setup) => setup.setup_id === aId) ?? studySetups[0];
  const selectedB = studySetups.find((setup) => setup.setup_id === bId) ?? studySetups[1];
  const rows = study && selectedA && selectedB ? diffParameters(study, selectedA.parameters, selectedB.parameters) : [];
  const changedCount = rows.filter((row) => row.changed).length;
  const save = () => {
    const trimmed = name.trim();
    if (!trimmed || !canSave || saving || !study) return;
    onSave(trimmed);
    setName('');
  };

  return (
    <section data-testid="setups-panel" className="fu-setups-panel">
      <h2>Setups{study ? ` — ${study.title}` : ''}</h2>
      <p>Setups store parameter values only. Runs remain {study?.claim_level ?? 'Level-0'}.</p>
      <div className="fu-setup-save-row">
        <input data-testid="setup-name" placeholder="Setup name" maxLength={200} value={name} onChange={(event) => setName(event.target.value)} />
        <button type="button" data-testid="setup-save" onClick={save} disabled={!name.trim() || !canSave || saving || !study}>Save setup</button>
      </div>
      {!canSave && <div data-testid="setup-save-blocked">Fix the parameter errors before saving</div>}
      {error && <div role="alert" data-testid="setups-error">{error}</div>}
      {loading && <p>Loading setups…</p>}
      <div data-testid="setup-list">
        {studySetups.length === 0 ? <p>No saved setups for this study</p> : studySetups.map((setup) => (
          <div data-testid="setup-item" key={setup.setup_id ?? `${setup.study_id}-${setup.name}`}>
            <span>{setup.name} ({(setup.setup_id ?? '').slice(0, 8)}){typeof setup.created_at === 'string' ? ` — ${setup.created_at}` : ''}</span>
            <button type="button" data-testid="setup-load" onClick={() => onLoad(setup)}>Load</button>
          </div>
        ))}
      </div>
      {studySetups.length >= 2 && selectedA && selectedB && (
        <div className="fu-setup-diff">
          <div className="fu-setup-diff-selects">
            <select data-testid="setup-diff-a" value={selectedA.setup_id} onChange={(event) => setAId(event.target.value)}>{studySetups.map((setup) => <option key={setup.setup_id} value={setup.setup_id}>{setup.name}</option>)}</select>
            <select data-testid="setup-diff-b" value={selectedB.setup_id} onChange={(event) => setBId(event.target.value)}>{studySetups.map((setup) => <option key={setup.setup_id} value={setup.setup_id}>{setup.name}</option>)}</select>
          </div>
          <table data-testid="setup-diff"><caption>Parameter difference</caption><thead><tr><th>Parameter</th><th>Unit</th><th>A</th><th>B</th><th>Δ (B − A)</th></tr></thead><tbody>{rows.map((row) => <tr data-testid={`setup-diff-row-${row.name}`} className={row.changed ? 'is-changed' : undefined} key={row.name}><td>{row.label}</td><td>{row.unit}</td><td className="fu-num">{formatValue(row.a)}</td><td className="fu-num">{formatValue(row.b)}</td><td className="fu-num">{formatValue(row.delta)}</td></tr>)}</tbody></table>
          <div data-testid="setup-diff-summary">{changedCount} of {rows.length} parameters differ</div>
        </div>
      )}
    </section>
  );
}
