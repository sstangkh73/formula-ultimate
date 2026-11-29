import type { ReactNode } from 'react';
import type { Study } from '../api/types';
import { Play, Square } from 'lucide-react';
import { ParameterForm } from '../params/ParameterForm';

interface PropertyPanelProps {
  studies: Study[];
  selectedStudyId: string;
  onStudyChange: (id: string) => void;
  draft: Record<string, string>;
  seed: string;
  touched: Set<string>;
  onDraftChange: (name: string, value: string) => void;
  onSeedChange: (value: string) => void;
  onTouch: (name: string) => void;
  onSeedTouch: () => void;
  onApply: () => void;
  onCancel: () => void;
  validationErrors: Record<string, string>;
  runActive: boolean;
  onRun: () => void;
  onStop: () => void;
  runError: string | null;
  extra?: ReactNode;
}

export function PropertyPanel({
  studies,
  selectedStudyId,
  onStudyChange,
  draft,
  seed,
  touched,
  onDraftChange,
  onSeedChange,
  onTouch,
  onSeedTouch,
  onApply,
  onCancel,
  validationErrors,
  runActive,
  onRun,
  onStop,
  runError,
  extra,
}: PropertyPanelProps) {
  const study = studies.find((item) => item.study_id === selectedStudyId);

  return (
    <aside className="fu-property" data-testid="property-panel">
      <h2>Parameters</h2>
      <label htmlFor="study-select">Study</label>
      <select
        id="study-select"
        data-testid="study-select"
        value={selectedStudyId}
        onChange={(event) => onStudyChange(event.target.value)}
      >
        {studies.map((item) => (
          <option key={item.study_id} value={item.study_id}>
            {item.title}
          </option>
        ))}
      </select>
      <span className="fu-claim" data-testid="claim-badge">
        {study?.claim_level ?? 'Level-0'}
      </span>
      <ParameterForm
        study={study}
        draft={draft}
        seed={seed}
        touched={touched}
        onDraftChange={onDraftChange}
        onSeedChange={onSeedChange}
        onTouch={onTouch}
        onSeedTouch={onSeedTouch}
        onApply={onApply}
        onCancel={onCancel}
      />
      {runError && (
        <div role="alert" className="fu-api-error">
          {runError}
        </div>
      )}
      <div className="fu-run-bar">
        <button
          type="button"
          data-testid="run-button"
          onClick={onRun}
          disabled={!study || Object.keys(validationErrors).length > 0 || runActive}
        >
          <Play size={14} />
          Run
        </button>
        <button type="button" data-testid="stop-button" onClick={onStop} disabled={!runActive}>
          <Square size={14} />
          Stop
        </button>
      </div>
      {extra}
    </aside>
  );
}
