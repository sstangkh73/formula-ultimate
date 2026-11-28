import type { Study } from '../api/types';

interface PropertyPanelProps {
  studies: Study[];
  selectedStudyId: string;
  onStudyChange: (id: string) => void;
}

export function PropertyPanel({ studies, selectedStudyId, onStudyChange }: PropertyPanelProps) {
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
      <div className="fu-parameter-list">
        {study?.parameters.map((parameter) => (
          <div className="fu-parameter" key={parameter.name}>
            <span>{parameter.label}</span>
            <span className="fu-num">{parameter.default}</span>
            <span>{parameter.unit}</span>
          </div>
        ))}
      </div>
    </aside>
  );
}
