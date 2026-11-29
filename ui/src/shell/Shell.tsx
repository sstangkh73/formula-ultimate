import { useCallback, useEffect, useMemo, useRef, useState, type CSSProperties } from 'react';
import { HelpCircle } from 'lucide-react';
import { isTerminal, type Circuit, type Corridor, type RunRecord, type Setup, type Study, type SweepRequest, type SweepResult } from '../api/types';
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
import { CircuitCatalogue } from '../circuit/CircuitCatalogue';
import { TrackMap } from '../circuit/TrackMap';
import { TrackView3D, type RendererFactory } from '../viewport3d/TrackView3D';
import type { ViewFace } from '../viewport3d/scene';
import { WorkspaceSwitcher } from './WorkspaceSwitcher';
import { SetupsPanel } from '../setups/SetupsPanel';
import { ComparePanel } from '../results/ComparePanel';
import { SweepPanel } from '../sweep/SweepPanel';
import { SweepResult as SweepResultPanel } from '../sweep/SweepResult';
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
  catalogueClient?: { listCircuits?: () => Promise<Circuit[]>; listCorridors?: () => Promise<Corridor[]> };
  setupClient?: { createSetup?: (body: { name: string; study_id: string; parameters: Record<string, number> }) => Promise<Setup>; listSetups?: () => Promise<Setup[]> };
  compareClient?: { compareRuns?: (ids: string[]) => Promise<import('../api/types').CompareResult>; getTelemetry?: (id: string) => Promise<Telemetry> };
  sweepClient?: { createSweep?: (body: SweepRequest) => Promise<SweepResult>; getSweep?: (id: string) => Promise<SweepResult> };
  pollIntervalMs?: number;
  createRenderer3D?: RendererFactory;
}

export function Shell({ studies, selectedStudyId, onStudyChange, error, runClient = {}, catalogueClient, setupClient, compareClient, sweepClient, pollIntervalMs, createRenderer3D }: ShellProps) {
  const [workspace, setWorkspace] = useState<WorkspaceId>('simulate');
  const [logs, setLogs] = useState<string[]>([]);
  const [browserWidth, setBrowserWidth] = useState(220);
  const [propertyWidth, setPropertyWidth] = useState(280);
  const [bottomHeight, setBottomHeight] = useState(200);
  const [transform, setTransform] = useState({ scale: 1, offsetX: 0, offsetY: 0 });
  const [viewFace, setViewFace] = useState<ViewFace>('FRONT');
  const [viewMode, setViewMode] = useState<'2d' | '3d'>('2d');
  const [timeIndex, setTimeIndex] = useState(0);
  const study = studies.find((item) => item.study_id === selectedStudyId);
  const [draft, setDraft] = useState<Record<string, string>>({});
  const [applied, setApplied] = useState<Record<string, string>>({});
  const [seed, setSeed] = useState('0');
  const [appliedSeed, setAppliedSeed] = useState('0');
  const [touched, setTouched] = useState<Set<string>>(new Set());
  const studyKey = study?.study_id;
  const [formStudyKey, setFormStudyKey] = useState<string | undefined>(undefined);
  if (studyKey !== formStudyKey) {
    setFormStudyKey(studyKey);
    const next = study ? defaultDraft(study) : {};
    setDraft(next); setApplied(next); setTouched(new Set()); setSeed('0'); setAppliedSeed('0');
  }
  const [sweepDimensions, setSweepDimensions] = useState<1 | 2>(1);
  const [sweep, setSweep] = useState<SweepResult | null>(null);
  const [sweepError, setSweepError] = useState<string | null>(null);
  const [sweepLoading, setSweepLoading] = useState(false);
  const [sweepVisible, setSweepVisible] = useState(false);
  const sweepGeneration = useRef(0);
  const sweepTimeout = useRef<number | null>(null);
  const log = useCallback(
    (message: string) => setLogs((lines) => [...lines, `${new Date().toLocaleTimeString()} ${message}`]),
    [],
  );
  const { runs, activeRunId, statusText, error: runError, busy, start, stop } = useRunManager(runClient, { log, pollIntervalMs });
  const resultRun = useMemo(() => [...runs].reverse().find((entry) => isTerminal(entry.status) && entry.record), [runs]);
  const runClientRef = useRef(runClient);
  runClientRef.current = runClient;
  const [telemetry, setTelemetry] = useState<TelemetryState | undefined>();
  const [circuits, setCircuits] = useState<Circuit[]>([]);
  const [corridors, setCorridors] = useState<Corridor[]>([]);
  const [catalogueLoading, setCatalogueLoading] = useState(false);
  const [catalogueError, setCatalogueError] = useState<string | null>(null);
  const [selectedCorridorId, setSelectedCorridorId] = useState('');
  const catalogueLoadedRef = useRef(false);
  const [setups, setSetups] = useState<Setup[]>([]);
  const [setupsLoading, setSetupsLoading] = useState(false);
  const [setupsError, setSetupsError] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);
  const setupsLoadedRef = useRef(false);
  useEffect(() => {
    if (workspace !== 'setup' || setupsLoadedRef.current) return;
    setupsLoadedRef.current = true;
    if (!setupClient?.listSetups) {
      setSetupsError('setup API not available');
      log('Setup error: setup API not available');
      return;
    }
    setSetupsLoading(true);
    setupClient.listSetups().then(setSetups).catch((reason: unknown) => {
      const message = reason instanceof Error ? reason.message : String(reason);
      setSetupsError(message); log(`Setup error: ${message}`);
    }).finally(() => setSetupsLoading(false));
  }, [log, setupClient, workspace]);
  useEffect(() => {
    if (workspace !== 'circuit' || catalogueLoadedRef.current) return;
    catalogueLoadedRef.current = true;
    setCatalogueLoading(true);
    if (!catalogueClient?.listCircuits || !catalogueClient.listCorridors) {
      const message = 'catalogue API not available';
      setCatalogueError(message);
      setCatalogueLoading(false);
      log(`Catalogue error: ${message}`);
      return;
    }
    Promise.all([catalogueClient.listCircuits(), catalogueClient.listCorridors()])
      .then(([loadedCircuits, loadedCorridors]) => {
        setCircuits(loadedCircuits);
        setCorridors(loadedCorridors);
        setSelectedCorridorId(loadedCorridors[0]?.corridor_id ?? '');
      })
      .catch((reason: unknown) => {
        const message = reason instanceof Error ? reason.message : String(reason);
        setCatalogueError(message);
        log(`Catalogue error: ${message}`);
      })
      .finally(() => setCatalogueLoading(false));
  }, [catalogueClient, log, workspace]);
  useEffect(() => {
    const record = resultRun?.record;
    const corridorId = record?.study_id === 'corridor_lap' && record.status === 'completed' && typeof record.replay?.corridor_id === 'string'
      ? record.replay.corridor_id
      : null;
    if (corridorId && corridors.some((corridor) => corridor.corridor_id === corridorId)) setSelectedCorridorId(corridorId);
  }, [corridors, resultRun?.run_id, resultRun?.status]);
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
  const clearSweepTimeout = useCallback(() => {
    if (sweepTimeout.current !== null) {
      window.clearTimeout(sweepTimeout.current);
      sweepTimeout.current = null;
    }
  }, []);
  useEffect(() => {
    sweepGeneration.current += 1;
    clearSweepTimeout();
    setSweep(null);
    setSweepError(null);
    setSweepLoading(false);
    setSweepVisible(false);
  }, [clearSweepTimeout, selectedStudyId]);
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
  const logSweepCompleted = useCallback((completed: SweepResult) => {
    if (completed.best) log(`Sweep completed: ${completed.metric} best ${completed.best.metric_value} ${completed.metric_unit ?? ''}`);
    else log(`Sweep completed: ${completed.metric} no completed point`);
  }, [log]);
  const onStartSweep = useCallback((axes: { name: string; values: number[] }[]) => {
    markAllTouched();
    if (!study || Object.keys(validation.errors).length > 0) return;
    const createSweep = sweepClient?.createSweep;
    const getSweep = sweepClient?.getSweep;
    clearSweepTimeout();
    sweepGeneration.current += 1;
    const generation = sweepGeneration.current;
    setSweepVisible(true);
    setSweepLoading(true);
    setSweep(null);
    setSweepError(null);
    if (!createSweep || !getSweep) {
      const message = 'sweep API not available';
      setSweepError(message);
      setSweepLoading(false);
      log(`Sweep error: ${message}`);
      return;
    }
    const body: SweepRequest = { study_id: study.study_id, base_parameters: validation.values, axes, seed: validation.seed ?? 0 };
    void createSweep(body).then((created) => {
      if (generation !== sweepGeneration.current) return;
      setSweep(created);
      log(`Sweep started: ${created.sweep_id ?? 'unknown'} (${created.point_count ?? created.points.length} points)`);
      if (created.status === 'completed') {
        setSweepLoading(false);
        logSweepCompleted(created);
        return;
      }
      const poll = () => {
        if (generation !== sweepGeneration.current) return;
        void getSweep(created.sweep_id ?? '').then((updated) => {
          if (generation !== sweepGeneration.current) return;
          setSweep(updated);
          if (updated.status === 'completed') {
            setSweepLoading(false);
            logSweepCompleted(updated);
            return;
          }
          sweepTimeout.current = window.setTimeout(() => {
            sweepTimeout.current = null;
            poll();
          }, pollIntervalMs ?? 500);
        }).catch((reason: unknown) => {
          if (generation !== sweepGeneration.current) return;
          const message = reason instanceof Error ? reason.message : String(reason);
          setSweepError(message);
          setSweepLoading(false);
          log(`Sweep error: ${message}`);
        });
      };
      sweepTimeout.current = window.setTimeout(() => {
        sweepTimeout.current = null;
        poll();
      }, pollIntervalMs ?? 500);
    }).catch((reason: unknown) => {
      if (generation !== sweepGeneration.current) return;
      const message = reason instanceof Error ? reason.message : String(reason);
      setSweepError(message);
      setSweepLoading(false);
      log(`Sweep error: ${message}`);
    });
  }, [clearSweepTimeout, log, logSweepCompleted, markAllTouched, pollIntervalMs, study, sweepClient, validation]);
  useEffect(() => () => {
    sweepGeneration.current += 1;
    clearSweepTimeout();
  }, [clearSweepTimeout]);
  const reloadSetups = useCallback(async () => {
    if (!setupClient?.listSetups) return;
    setSetupsLoading(true);
    try { setSetups(await setupClient.listSetups()); setSetupsError(null); }
    catch (reason: unknown) { const message = reason instanceof Error ? reason.message : String(reason); setSetupsError(message); log(`Setup error: ${message}`); }
    finally { setSetupsLoading(false); }
  }, [log, setupClient]);
  const onSaveSetup = useCallback(async (name: string) => {
    markAllTouched();
    if (!study || Object.keys(validation.errors).length > 0) return;
    if (!setupClient?.createSetup) { setSetupsError('setup API not available'); log('Setup error: setup API not available'); return; }
    setSaving(true);
    try { await setupClient.createSetup({ name, study_id: study.study_id, parameters: validation.values }); log(`Setup saved: ${name}`); await reloadSetups(); }
    catch (reason: unknown) { const message = reason instanceof Error ? reason.message : String(reason); setSetupsError(message); log(`Setup error: ${message}`); }
    finally { setSaving(false); }
  }, [log, markAllTouched, reloadSetups, setupClient, study, validation.errors, validation.values]);
  const onLoadSetup = useCallback((setup: Setup) => {
    if (!study || setup.study_id !== study.study_id) return;
    const next = Object.fromEntries(study.parameters.map((parameter) => [parameter.name, setup.parameters[parameter.name] === undefined ? draft[parameter.name] ?? String(parameter.default) : String(setup.parameters[parameter.name])]));
    setDraft(next); setApplied(next); setTouched(new Set()); log(`Setup loaded: ${setup.name}`);
  }, [draft, log, study]);
  const onFit = useCallback(() => setTransform({ scale: 1, offsetX: 0, offsetY: 0 }), []);
  const selectedCorridor = corridors.find((corridor) => corridor.corridor_id === selectedCorridorId) ?? corridors[0];
  const corridorTelemetry = selectedCorridor && telemetry?.state === 'ready' && resultRun?.record?.study_id === 'corridor_lap'
    && telemetry.runId === resultRun.run_id && resultRun.record.status === 'completed'
    && resultRun.record.replay?.corridor_id === selectedCorridor.corridor_id ? telemetry.telemetry : undefined;
  const timelineTime = telemetry?.state === 'ready' ? telemetry.telemetry?.time_s : undefined;
  useEffect(() => setTimeIndex(0), [telemetry?.runId]);

  useShortcuts({ onRun, onStop, onFit });

  const command = (label: string, action?: 'run' | 'stop' | 'sweep-1d' | 'sweep-2d') => {
    if (action === 'run') {
      onRun();
    } else if (action === 'stop') {
      onStop();
    } else if (action === 'sweep-1d' || action === 'sweep-2d') {
      const nextDimensions = action === 'sweep-1d' ? 1 : 2;
      setSweepDimensions(nextDimensions);
      log(`Sweep dimensions: ${nextDimensions}D`);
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
        style={{ gridTemplateColumns: `${browserWidth}px 5px minmax(0, 1fr) 5px ${propertyWidth}px` }}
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
          <Viewport
            studyTitle={study?.title ?? ''}
            transform={transform}
            onTransform={setTransform}
            view={viewFace}
            onViewChange={setViewFace}
            className={workspace === 'circuit' ? 'fu-viewport-circuit' : undefined}
            content={workspace === 'setup' ? <SetupsPanel study={study} setups={setups} loading={setupsLoading} error={setupsError} canSave={Object.keys(validation.errors).length === 0} saving={saving} onSave={(name) => void onSaveSetup(name)} onLoad={onLoadSetup} /> : workspace === 'results' ? <ComparePanel runs={runs} compareRuns={compareClient?.compareRuns} getTelemetry={compareClient?.getTelemetry ?? runClient.getTelemetry} log={log} /> : workspace === 'circuit' ? (
              <div className="fu-circuit-view">
                <div className="fu-circuit-map-area">
                  <div className="fu-view-mode-toolbar" role="toolbar" aria-label="Circuit view mode">
                    <button type="button" data-testid="view-mode-2d" aria-pressed={viewMode === '2d'} onClick={() => setViewMode('2d')}>2D map</button>
                    <button type="button" data-testid="view-mode-3d" aria-pressed={viewMode === '3d'} onClick={() => setViewMode('3d')}>3D view</button>
                  </div>
                  {selectedCorridor ? (viewMode === '3d' ? <TrackView3D corridor={selectedCorridor} telemetry={corridorTelemetry} face={viewFace} zoom={transform.scale} panX={transform.offsetX} timeIndex={timeIndex} createRenderer={createRenderer3D} onError={(message) => log(`3D view error: ${message}`)} /> : <TrackMap corridor={selectedCorridor} telemetry={corridorTelemetry} transform={transform} timeIndex={corridorTelemetry ? timeIndex : undefined} />) : <div className="fu-circuit-placeholder">{catalogueError ?? (catalogueLoading ? 'Loading corridors…' : 'No corridors available.')}</div>}
                </div>
                <CircuitCatalogue circuits={circuits} corridors={corridors} selectedCorridorId={selectedCorridor?.corridor_id ?? selectedCorridorId} onSelectCorridor={setSelectedCorridorId} loading={catalogueLoading} error={catalogueError} />
              </div>
            ) : workspace === 'simulate' && sweepVisible ? <SweepResultPanel result={sweep} error={sweepError} loading={sweepLoading} study={study} onClose={() => setSweepVisible(false)} /> : undefined}
          />
          <Splitter
            orientation="horizontal"
            size={bottomHeight}
            min={120}
            max={480}
            onResize={setBottomHeight}
            label="Bottom panel height"
          />
          <BottomPanel logs={logs} record={resultRun?.record ?? null} telemetry={telemetry} />
          <Timeline timeS={timelineTime} index={timeIndex} onIndexChange={setTimeIndex} />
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
          extra={workspace === 'simulate' ? <SweepPanel study={study} baseValues={validation.values} baseValid={Object.keys(validation.errors).length === 0} dimensions={sweepDimensions} onDimensionsChange={setSweepDimensions} busy={sweepLoading} onStart={onStartSweep} /> : undefined}
        />
      </div>
      <StatusBar studyId={selectedStudyId} claim={study?.claim_level ?? 'Level-0'} statusText={statusText} activeRunId={activeRunId} runs={runs} />
    </main>
  );
}
