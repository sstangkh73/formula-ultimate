import { useState, type ReactNode } from 'react';
import { ChevronDown, ChevronRight, File, Folder } from 'lucide-react';
import type { Study } from '../api/types';

interface BrowserTreeProps {
  studies: Study[];
  selectedStudyId: string;
  onStudyChange: (id: string) => void;
  runs: Array<{ run_id: string; study_id: string; status: string }>;
}

export function BrowserTree({ studies, selectedStudyId, onStudyChange, runs }: BrowserTreeProps) {
  const [expanded, setExpanded] = useState<Record<string, boolean>>({
    setup: true,
    studies: true,
    circuit: true,
    runs: true,
  });

  const folder = (id: string, label: string, children: ReactNode) => (
    <>
      <button
        className="fu-tree-folder"
        role="treeitem"
        aria-expanded={expanded[id]}
        type="button"
        onClick={() => setExpanded((state) => ({ ...state, [id]: !state[id] }))}
      >
        {expanded[id] ? <ChevronDown size={14} /> : <ChevronRight size={14} />}
        <Folder size={15} />
        {label}
      </button>
      {expanded[id] && <div className="fu-tree-children">{children}</div>}
    </>
  );

  return (
    <aside className="fu-browser" data-testid="browser-tree">
      <h2>Model browser</h2>
      <div role="tree">
        {folder(
          'setup',
          'Setup',
          <>
            {['Powertrain', 'Energy store', 'Thermal'].map((label) => (
              <div className="fu-tree-leaf" role="treeitem" key={label}>
                <File size={14} />
                {label}
              </div>
            ))}
          </>,
        )}
        {folder('circuit', 'Circuit', null)}
        {folder(
          'studies',
          'Studies',
          studies.map((study) => (
            <button
              className={`fu-tree-leaf fu-tree-study ${study.study_id === selectedStudyId ? 'is-selected' : ''}`}
              role="treeitem"
              type="button"
              key={study.study_id}
              onClick={() => onStudyChange(study.study_id)}
            >
              <File size={14} />
              {study.title}
            </button>
          )),
        )}
        {folder(
          'runs',
          'Runs',
          <div data-testid="run-history">
            {runs.length === 0 ? (
              <div className="fu-tree-empty">No runs yet</div>
            ) : (
              runs.map((run) => (
                <div data-testid="run-item" role="treeitem" key={run.run_id}>
                  <span className="fu-num">{run.run_id.slice(0, 8)}</span>
                  {' '}
                  {run.study_id}
                  {' '}
                  <span className={`fu-status-${run.status}`}>{run.status}</span>
                </div>
              ))
            )}
          </div>,
        )}
      </div>
    </aside>
  );
}
