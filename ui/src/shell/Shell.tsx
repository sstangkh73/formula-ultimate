import { useCallback, useEffect, useMemo, useRef, useState, type CSSProperties } from 'react';
import { HelpCircle } from 'lucide-react';
import { isTerminal, type RunRecord, type Study } from '../api/types';
import type { Telemetry } from '../api/types';
import { defaultDraft, parseParameterValue, parseSeed } from '../params/validation';
import type { RunClient } from '../run/useRunManager';
import { useRunManager } from '../run/useRunManager';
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

export type TelemetryState = {
  runId: string;
  state: 'loading' | 'ready' | 'error' | 'unavailable';
  telemetry?: Telemetry;
  error?: string;
};

interface ShellProps {
  studies: Study[];
  selectedStudyId: string;
  onStudyChange: (id: string) => void;
  error: string | null;
  runClient?: RunClient;
  pollIntervalMs?: number;
}

export function Shell({ studies, selectedStudyId, onStudyChange, error, runClient = {}, pollIntervalMs }: ShellProps) {
  const [workspace, setWorkspace] = useState<WorkspaceId>('simulate');
  const [logs, setLogs] = useState<string[]>([]);
  const [browserWidth, setBrowserWidth] = useState(220);
  const [propertyWidth, setPropertyWidth] = useState(280);
  const [bottomHeight, setBottomHeight] = useState(200);
  const [transform, setTransform] = useState({ scale: 1, offsetX: 0, offsetY: 0 });
  const study = studies.find((item) => item.study_id === selectedStudyId);
  const [draft, setDraft] = useState<Record<string, string>>({});
  const [applied, setApplied] = useState<Record<string, string>>({});
  const [seed, setSeed] = useState('0');
  const [appliedSeed, setAppliedSeed] = useState('0');
  const [touched, setTouched] = useState<Set<string>>(new Set());
  const log = useCallback(
    (message: string) => setLogs((lines) => [...lines, `${new Date().toLocaleTimeString()} ${message}`]),
    [],
  );
  const { runs, activeRunId, statusText, error: runError, busy, start, stop } = useRunManager(runClient, { log, pollIntervalMs });
  const resultRun = useMemo(() => [...runs].reverse().find((entry) => isTerminal(entry.status) && entry.record), [runs]);
  const runClientRef = useRef(runClient);
  runClientRef.current = runClient;
  const [telemetry, setTelemetry] = useState<TelemetryState | undefined>();
  useEffect(() => {
    if (!resultRun?.record) {
      setTelemetry(undefined);
      return;
    }
    const record: RunRecord = resultRun.record;
    if (record.status !== 'completed') {
      setTelemetry({
        runId: record.run_id,
        state: 'unavailable',
        error: record.error ?? 'run did not complete',
      });
      return;
    }
    const getTelemetry = runClientRef.current.getTelemetry;
    if (!getTelemetry) {
      setTelemetry({
        runId: record.run_id,
        state: 'unavailable',
        error: 'telemetry API not available',
      });
      return;
    }
    let current = true;
    setTelemetry({ runId: record.run_id, state: 'loading' });
    getTelemetry(record.run_id)
      .then((loaded) => {
        if (current) {
          setTelemetry({ runId: record.run_id, state: 'ready', telemetry: loaded });
        }
      })
      .catch((reason: unknown) => {
        if (!current) return;
        const message = reason instanceof Error ? reason.message : String(reason);
        setTelemetry({ runId: record.run_id, state: 'error', error: message });
        log(`Telemetry error: ${message}`);
      });
    return () => {
      current = false;
    };
  }, [log, resultRun?.run_id, resultRun?.status]);
  useEffect(() => {
    if (!study) {
      setDraft({});
      setApplied({});
      setTouched(new Set());
      setSeed('0');
      setAppliedSeed('0');
      return;
    }
    const next = defaultDraft(study);
    setDraft(next);
    setApplied(next);
    setTouched(new Set());
    setSeed('0');
    setAppliedSeed('0');
  }, [study]);
  const validation = useMemo(() => {
    const values: Record<string, number> = {};
    const errors: Record<string, string> = {};
    study?.parameters.forEach((parameter) => {
      const result = parseParameterValue(draft[parameter.name] ?? '', parameter);
      if (result.value === null) errors[parameter.name] = result.error ?? '';
      else values[parameter.name] = result.value;
    });
    const seedResult = parseSeed(seed);
    if (seedResult.error) errors.seed = seedResult.error;
    return { values, errors, seed: seedResult.value };
  }, [draft, seed, study]);
  const markAllTouched = useCallback(() => setTouched(new Set([...(study?.parameters.map((item) => item.name) ?? []), 'seed'])), [study]);
  const onApply = useCallback(() => {
    markAllTouched();
    if (Object.keys(validation.errors).length > 0) return;
    setApplied({ ...draft });
    setAppliedSeed(seed);
    log('Parameters applied');
  }, [draft, log, markAllTouched, seed, validation.errors]);
  const onCancel = useCallback(() => {
    setDraft({ ...applied });
    setSeed(appliedSeed);
    setTouched(new Set());
  }, [applied, appliedSeed]);
  const onRun = useCallback(() => {
    log('Run requested');
    if (!study || Object.keys(validation.errors).length > 0) {
      markAllTouched(); log('Run blocked: fix the parameter errors'); return;
    }
    void start(study.study_id, validation.values, validation.seed ?? 0);
  }, [log, markAllTouched, start, study, validation]);
  const onStop = useCallback(() => {
    log('Stop requested');
    stop();
  }, [log, stop]);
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
          runs={runs}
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
          <BottomPanel logs={logs} record={resultRun?.record ?? null} telemetry={telemetry} />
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
          draft={draft}
          seed={seed}
          touched={touched}
          onDraftChange={(name, value) => setDraft((current) => ({ ...current, [name]: value }))}
          onSeedChange={setSeed}
          onTouch={(name) => setTouched((current) => new Set(current).add(name))}
          onSeedTouch={() => setTouched((current) => new Set(current).add('seed'))}
          onApply={onApply}
          onCancel={onCancel}
          validationErrors={validation.errors}
          runActive={busy}
          onRun={onRun}
          onStop={onStop}
          runError={runError}
        />
      </div>
      <StatusBar studyId={selectedStudyId} claim={study?.claim_level ?? 'Level-0'} statusText={statusText} activeRunId={activeRunId} runs={runs} />
    </main>
  );
}
