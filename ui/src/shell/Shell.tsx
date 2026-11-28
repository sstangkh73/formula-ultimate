import { useCallback, useState, type CSSProperties } from 'react';
import { HelpCircle } from 'lucide-react';
import type { Study } from '../api/types';
import { AppMenu } from './AppMenu';
import { BrowserTree } from './BrowserTree';
import { BottomPanel } from './BottomPanel';
import { PropertyPanel } from './PropertyPanel';
import { QuickAccess } from './QuickAccess';
import { Ribbon } from './Ribbon';
import { Splitter } from './Splitter';
import { StatusBar } from './StatusBar';
import { Timeline } from './Timeline';
import { useShortcuts } from './useShortcuts';
import { Viewport } from './Viewport';
import { WorkspaceSwitcher } from './WorkspaceSwitcher';
import type { WorkspaceId } from './workspaces';
import './shell.css';

interface ShellProps {
  studies: Study[];
  selectedStudyId: string;
  onStudyChange: (id: string) => void;
  error: string | null;
}

export function Shell({ studies, selectedStudyId, onStudyChange, error }: ShellProps) {
  const [workspace, setWorkspace] = useState<WorkspaceId>('simulate');
  const [logs, setLogs] = useState<string[]>([]);
  const [browserWidth, setBrowserWidth] = useState(220);
  const [propertyWidth, setPropertyWidth] = useState(280);
  const [bottomHeight, setBottomHeight] = useState(200);
  const [transform, setTransform] = useState({ scale: 1, offsetX: 0, offsetY: 0 });
  const study = studies.find((item) => item.study_id === selectedStudyId);
  const log = useCallback(
    (message: string) => setLogs((lines) => [...lines, `${new Date().toLocaleTimeString()} ${message}`]),
    [],
  );
  const onRun = useCallback(() => log('Run requested'), [log]);
  const onStop = useCallback(() => log('Stop requested'), [log]);
  const onFit = useCallback(() => setTransform({ scale: 1, offsetX: 0, offsetY: 0 }), []);

  useShortcuts({ onRun, onStop, onFit });

  const command = (label: string, action?: 'run' | 'stop') => {
    if (action === 'run') {
      onRun();
    } else if (action === 'stop') {
      onStop();
    } else {
      log(`${label} is not available yet`);
    }
  };

  return (
    <main className="fu-shell">
      <header className="fu-topbar">
        <AppMenu onCommand={(label) => log(`${label} is not available yet`)} />
        <QuickAccess />
        <h1>Formula Ultimate Workbench</h1>
        <button type="button" className="fu-help" aria-label="Help">
          <HelpCircle size={17} />
        </button>
      </header>
      <WorkspaceSwitcher
        active={workspace}
        onChange={(id) => {
          setWorkspace(id);
          log(`Workspace: ${id}`);
        }}
      />
      <Ribbon workspace={workspace} onCommand={command} />
      {error && <div role="alert" className="fu-api-error">{error}</div>}
      <div
        className="fu-work-area"
        style={{ gridTemplateColumns: `${browserWidth}px 1fr ${propertyWidth}px` }}
      >
        <BrowserTree
          studies={studies}
          selectedStudyId={selectedStudyId}
          onStudyChange={onStudyChange}
        />
        <Splitter
          orientation="vertical"
          size={browserWidth}
          min={160}
          max={420}
          onResize={setBrowserWidth}
          label="Browser width"
        />
        <div
          className="fu-center-column"
          style={{ '--bottom-height': `${bottomHeight}px` } as CSSProperties}
        >
          <Viewport studyTitle={study?.title ?? ''} transform={transform} onTransform={setTransform} />
          <Splitter
            orientation="horizontal"
            size={bottomHeight}
            min={120}
            max={480}
            onResize={setBottomHeight}
            label="Bottom panel height"
          />
          <BottomPanel logs={logs} />
          <Timeline />
        </div>
        <Splitter
          orientation="vertical"
          size={propertyWidth}
          min={220}
          max={480}
          onResize={setPropertyWidth}
          label="Property width"
        />
        <PropertyPanel
          studies={studies}
          selectedStudyId={selectedStudyId}
          onStudyChange={onStudyChange}
        />
      </div>
      <StatusBar studyId={selectedStudyId} claim={study?.claim_level ?? 'Level-0'} />
    </main>
  );
}
