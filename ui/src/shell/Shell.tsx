import { useCallback, useEffect, useMemo, useRef, useState, type CSSProperties } from 'react';
import { HelpCircle } from 'lucide-react';
import { isTerminal, type AssistantResponse, type Circuit, type Corridor, type OptimizationRequest, type OptimizationResult, type RunRecord, type Setup, type Study, type SweepRequest, type SweepResult, type Vehicle } from '../api/types';
import type { Telemetry, VehicleFile } from '../api/types';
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
import { VehiclePanel } from '../vehicles/VehiclePanel';
import { VehicleView3D } from '../vehicles/VehicleView3D';
import { circuitFromTelemetry, exportFileName, readJsonFile, vehicleDraft } from '../vehicles/vehicleDraft';
import { ComparePanel } from '../results/ComparePanel';
import { SweepPanel } from '../sweep/SweepPanel';
import { SweepResult as SweepResultPanel } from '../sweep/SweepResult';
import { OptimizerPanel } from '../tune/OptimizerPanel';
import { AssistantPanel } from '../tune/AssistantPanel';
import { ChatPanel } from '../tune/ChatPanel';
import { useChat } from '../tune/useChat';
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
  vehicleClient?: { listVehicles?: () => Promise<Vehicle[]>; createVehicle?: (file: VehicleFile) => Promise<Vehicle>; exportVehicle?: (id: string) => Promise<VehicleFile>; uploadVehicleModel?: (id: string, data: ArrayBuffer | Blob) => Promise<Vehicle>; getVehicleModel?: (id: string) => Promise<ArrayBuffer> };
  compareClient?: { compareRuns?: (ids: string[]) => Promise<import('../api/types').CompareResult>; getTelemetry?: (id: string) => Promise<Telemetry> };
  sweepClient?: { createSweep?: (body: SweepRequest) => Promise<SweepResult>; getSweep?: (id: string) => Promise<SweepResult> };
  tuneClient?: { createOptimization?: (body: OptimizationRequest) => Promise<OptimizationResult>; getOptimization?: (id: string) => Promise<OptimizationResult>; explainRun?: (runId: string) => Promise<AssistantResponse>; listProviders?: () => Promise<import('../api/types').ProviderInfo[]>; saveProvider?: (name: string, body: import('../api/types').ProviderSettingsBody) => Promise<import('../api/types').ProviderInfo[]>; deleteProvider?: (name: string) => Promise<import('../api/types').ProviderInfo[]>; chat?: (body: import('../api/types').ChatRequest, signal?: AbortSignal) => Promise<import('../api/types').ChatResponse> };
  pollIntervalMs?: number;
  createRenderer3D?: RendererFactory;
}

export function Shell({ studies, selectedStudyId, onStudyChange, error, runClient = {}, catalogueClient, setupClient, vehicleClient, compareClient, sweepClient, tuneClient, pollIntervalMs, createRenderer3D }: ShellProps) {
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
  const [vehicles, setVehicles] = useState<Vehicle[]>([]);
  const [selectedVehicleId, setSelectedVehicleId] = useState('');
  const [vehiclesLoading, setVehiclesLoading] = useState(false);
  const [vehiclesError, setVehiclesError] = useState<string | null>(null);
  const [vehicleBusy, setVehicleBusy] = useState(false);
  const [modelVersion, setModelVersion] = useState(0);
  const selectedVehicle = vehicles.find((item) => item.vehicle_id === selectedVehicleId);
  const onStudyChangeFromShell = useCallback((id: string) => {
    if (selectedVehicleId && id !== selectedVehicle?.study_id) setSelectedVehicleId('');
    onStudyChange(id);
  }, [onStudyChange, selectedVehicle?.study_id, selectedVehicleId]);
  const [draft, setDraft] = useState<Record<string, string>>({});
  const [applied, setApplied] = useState<Record<string, string>>({});
  const [seed, setSeed] = useState('0');
  const [appliedSeed, setAppliedSeed] = useState('0');
  const [touched, setTouched] = useState<Set<string>>(new Set());
  const studyKey = study?.study_id;
  const [formStudyKey, setFormStudyKey] = useState<string | undefined>(undefined);
  if (studyKey !== formStudyKey) {
    setFormStudyKey(studyKey);
    const next = study ? (selectedVehicle?.study_id === study.study_id ? vehicleDraft(study, selectedVehicle) : defaultDraft(study)) : {};
    setDraft(next); setApplied(next); setTouched(new Set()); setSeed('0'); setAppliedSeed('0');
  }
  const [sweepDimensions, setSweepDimensions] = useState<1 | 2>(1);
  const [sweep, setSweep] = useState<SweepResult | null>(null);
  const [sweepError, setSweepError] = useState<string | null>(null);
  const [sweepLoading, setSweepLoading] = useState(false);
  const [sweepVisible, setSweepVisible] = useState(false);
  const sweepGeneration = useRef(0);
  const sweepTimeout = useRef<number | null>(null);
  const [optimizer, setOptimizer] = useState<OptimizationResult | null>(null);
  const [optimizerError, setOptimizerError] = useState<string | null>(null);
  const [optimizerLoading, setOptimizerLoading] = useState(false);
  const optimizerGeneration = useRef(0);
  const optimizerTimeout = useRef<number | null>(null);
  const [assistant, setAssistant] = useState<AssistantResponse | null>(null);
  const [assistantError, setAssistantError] = useState<string | null>(null);
  const [assistantLoading, setAssistantLoading] = useState(false);
  const [assistantRunId, setAssistantRunId] = useState<string | null>(null);
  const assistantGeneration = useRef(0);
  const log = useCallback(
    (message: string) => setLogs((lines) => [...lines, `${new Date().toLocaleTimeString()} ${message}`]),
    [],
  );
  const { runs, activeRunId, statusText, error: runError, busy, start, stop, addExternalRun } = useRunManager(runClient, { log, pollIntervalMs });
  const onRunsStarted = useCallback((records: RunRecord[]) => records.forEach(addExternalRun), [addExternalRun]);
  const chatGetRun = useMemo(() => runClient.getRun ? (id: string) => runClient.getRun!(id) : undefined, [runClient]);
  const chatListProviders = useMemo(() => tuneClient?.listProviders, [tuneClient]);
  const chatRequest = useMemo(() => tuneClient?.chat, [tuneClient]);
  const chatSaveProvider = useMemo(() => tuneClient?.saveProvider, [tuneClient]);
  const chatDeleteProvider = useMemo(() => tuneClient?.deleteProvider, [tuneClient]);
  const chat = useChat({ listProviders: chatListProviders, saveProvider: chatSaveProvider, deleteProvider: chatDeleteProvider, chat: chatRequest, getRun: chatGetRun, onRunsStarted, log });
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
  const vehiclesLoadedRef = useRef(false);
  useEffect(() => {
    if (workspace !== 'setup' || vehiclesLoadedRef.current) return;
    vehiclesLoadedRef.current = true;
    if (!vehicleClient?.listVehicles) { setVehiclesError('vehicle API not available'); log('Vehicle error: vehicle API not available'); return; }
    setVehiclesLoading(true);
    vehicleClient.listVehicles().then(setVehicles).catch((reason: unknown) => { const message = formatRequestError(reason); setVehiclesError(message); log(`Vehicle error: ${message}`); }).finally(() => setVehiclesLoading(false));
  }, [log, vehicleClient, workspace]);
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
  const clearOptimizerTimeout = useCallback(() => {
    if (optimizerTimeout.current !== null) {
      window.clearTimeout(optimizerTimeout.current);
      optimizerTimeout.current = null;
    }
  }, []);
  useEffect(() => {
    optimizerGeneration.current += 1;
    clearOptimizerTimeout();
    setOptimizer(null);
    setOptimizerError(null);
    setOptimizerLoading(false);
    assistantGeneration.current += 1;
    setAssistant(null);
    setAssistantRunId(null);
    setAssistantError(null);
    setAssistantLoading(false);
  }, [clearOptimizerTimeout, selectedStudyId]);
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
    void start(study.study_id, validation.values, validation.seed ?? 0, selectedVehicle?.study_id === study.study_id ? selectedVehicle.vehicle_id : undefined);
  }, [log, markAllTouched, selectedVehicle, start, study, validation]);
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
  const formatRequestError = (reason: unknown) => {
    if (reason && typeof reason === 'object' && 'detail' in reason) return String((reason as { detail: unknown }).detail);
    return reason instanceof Error ? reason.message : String(reason);
  };
  const onStartOptimizer = useCallback((variables: { name: string; minimum: number; maximum: number }[], budget: number) => {
    markAllTouched();
    if (!study || Object.keys(validation.errors).length > 0) return;
    const createOptimization = tuneClient?.createOptimization;
    const getOptimization = tuneClient?.getOptimization;
    clearOptimizerTimeout();
    optimizerGeneration.current += 1;
    const generation = optimizerGeneration.current;
    setOptimizerLoading(true); setOptimizer(null); setOptimizerError(null);
    if (!createOptimization || !getOptimization) { const message = 'optimizer API not available'; setOptimizerError(message); setOptimizerLoading(false); log(`Optimizer error: ${message}`); return; }
    const body: OptimizationRequest = { study_id: study.study_id, base_parameters: validation.values, variables, budget, seed: validation.seed ?? 0 };
    void createOptimization(body).then((created) => {
      if (generation !== optimizerGeneration.current) return;
      setOptimizer(created); log(`Optimizer started: ${created.optimization_id ?? 'unknown'} (budget ${created.budget ?? budget})`);
      const finish = (updated: OptimizationResult) => {
        setOptimizerLoading(false);
        if (updated.status === 'completed') log(`Optimizer completed: ${updated.metric} best ${updated.best?.metric_value ?? 'no completed evaluation'} ${updated.metric_unit ?? ''}`);
        else log(`Optimizer failed: ${updated.error ?? updated.status}`);
      };
      if (isTerminal(created.status)) { finish(created); return; }
      const poll = () => {
        if (generation !== optimizerGeneration.current) return;
        void getOptimization(created.optimization_id ?? '').then((updated) => {
          if (generation !== optimizerGeneration.current) return;
          setOptimizer(updated);
          if (isTerminal(updated.status)) { finish(updated); return; }
          optimizerTimeout.current = window.setTimeout(() => { optimizerTimeout.current = null; poll(); }, pollIntervalMs ?? 500);
        }).catch((reason: unknown) => { if (generation !== optimizerGeneration.current) return; const message = formatRequestError(reason); setOptimizerError(message); setOptimizerLoading(false); log(`Optimizer error: ${message}`); });
      };
      optimizerTimeout.current = window.setTimeout(() => { optimizerTimeout.current = null; poll(); }, pollIntervalMs ?? 500);
    }).catch((reason: unknown) => { if (generation !== optimizerGeneration.current) return; const message = formatRequestError(reason); setOptimizerError(message); setOptimizerLoading(false); log(`Optimizer error: ${message}`); });
  }, [clearOptimizerTimeout, log, markAllTouched, pollIntervalMs, study, tuneClient, validation]);
  useEffect(() => () => { optimizerGeneration.current += 1; clearOptimizerTimeout(); }, [clearOptimizerTimeout]);
  const onExplain = useCallback(() => {
    const record = resultRun?.record;
    if (!record || !tuneClient?.explainRun) { log('Explain run is not available'); return; }
    assistantGeneration.current += 1;
    const generation = assistantGeneration.current;
    setAssistantLoading(true); setAssistantError(null);
    void tuneClient.explainRun(record.run_id).then((reply) => {
      if (generation !== assistantGeneration.current) return;
      setAssistant(reply); setAssistantRunId(record.run_id); log(`Assistant (${reply.provider}) explained run ${record.run_id}`);
    }).catch((reason: unknown) => {
      if (generation !== assistantGeneration.current) return;
      const message = formatRequestError(reason); setAssistantError(message); log(`Assistant error: ${message}`);
    }).finally(() => { if (generation === assistantGeneration.current) setAssistantLoading(false); });
  }, [log, resultRun?.record, tuneClient]);
  const applyAssistantSuggestion = useCallback((parameter: string, value: number) => {
    if (!study) return;
    const nextDraft = { ...draft, [parameter]: String(value) };
    setDraft(nextDraft); setApplied(nextDraft); setTouched(new Set());
    log(`Assistant suggestion run: ${parameter}=${value}`);
    const nextValues = { ...validation.values, [parameter]: value };
    void start(study.study_id, nextValues, validation.seed ?? 0, selectedVehicle?.study_id === study.study_id ? selectedVehicle.vehicle_id : undefined);
  }, [draft, log, selectedVehicle, start, study, validation.seed, validation.values]);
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
  const selectVehicle = useCallback((vehicle: Vehicle) => {
    setSelectedVehicleId(vehicle.vehicle_id);
    const vehicleStudy = studies.find((item) => item.study_id === vehicle.study_id);
    if (!vehicleStudy) { log(`Vehicle error: study ${vehicle.study_id} is not available`); return; }
    if (selectedStudyId === vehicle.study_id) {
      const next = vehicleDraft(vehicleStudy, vehicle);
      setDraft(next); setApplied(next); setTouched(new Set());
    } else {
      onStudyChange(vehicle.study_id);
    }
    log(`Vehicle selected: ${vehicle.name}`);
  }, [log, onStudyChange, selectedStudyId, studies]);
  const onSelectVehicle = useCallback((id: string) => {
    if (!id) { setSelectedVehicleId(''); return; }
    const vehicle = vehicles.find((item) => item.vehicle_id === id);
    if (vehicle) selectVehicle(vehicle);
  }, [selectVehicle, vehicles]);
  const onImportVehicle = useCallback(async (file: File) => {
    if (!vehicleClient?.createVehicle) { setVehiclesError('vehicle API not available'); return; }
    setVehicleBusy(true); setVehiclesError(null);
    try {
      const created = await vehicleClient.createVehicle(await readJsonFile(file) as VehicleFile);
      setVehicles((current) => [...current.filter((item) => item.vehicle_id !== created.vehicle_id), created]);
      selectVehicle(created);
      log(`Vehicle imported: ${created.name}`);
    } catch (reason: unknown) { const message = formatRequestError(reason); setVehiclesError(message); log(`Vehicle error: ${message}`); }
    finally { setVehicleBusy(false); }
  }, [log, selectVehicle, vehicleClient]);
  const onUploadVehicleModel = useCallback(async (file: File) => {
    if (!selectedVehicleId || !vehicleClient?.uploadVehicleModel) { setVehiclesError('vehicle API not available'); return; }
    setVehicleBusy(true); setVehiclesError(null);
    try {
      const data = file.arrayBuffer ? await file.arrayBuffer() : await new Response(file).arrayBuffer();
      const updated = await vehicleClient.uploadVehicleModel(selectedVehicleId, data);
      setVehicles((current) => current.map((item) => item.vehicle_id === updated.vehicle_id ? updated : item));
      setModelVersion((current) => current + 1);
      log(`Vehicle model uploaded: ${updated.name}`);
    } catch (reason: unknown) { const message = formatRequestError(reason); setVehiclesError(message); log(`Vehicle error: ${message}`); }
    finally { setVehicleBusy(false); }
  }, [log, selectedVehicleId, vehicleClient]);
  const onExportVehicle = useCallback(async () => {
    if (!selectedVehicle || !vehicleClient?.exportVehicle) { setVehiclesError('vehicle API not available'); return; }
    setVehicleBusy(true); setVehiclesError(null);
    try {
      const file = await vehicleClient.exportVehicle(selectedVehicle.vehicle_id);
      const url = URL.createObjectURL(new Blob([JSON.stringify(file, null, 2)], { type: 'application/json' }));
      const anchor = document.createElement('a'); anchor.href = url; anchor.download = exportFileName(selectedVehicle.name); anchor.click(); URL.revokeObjectURL(url);
      log(`Vehicle exported: ${selectedVehicle.name}`);
    } catch (reason: unknown) { const message = formatRequestError(reason); setVehiclesError(message); log(`Vehicle error: ${message}`); }
    finally { setVehicleBusy(false); }
  }, [log, selectedVehicle, vehicleClient]);
  const onFit = useCallback(() => setTransform({ scale: 1, offsetX: 0, offsetY: 0 }), []);
  const selectedCorridor = corridors.find((corridor) => corridor.corridor_id === selectedCorridorId) ?? corridors[0];
  const corridorTelemetry = selectedCorridor && telemetry?.state === 'ready' && resultRun?.record?.study_id === 'corridor_lap'
    && telemetry.runId === resultRun.run_id && resultRun.record.status === 'completed'
    && resultRun.record.replay?.corridor_id === selectedCorridor.corridor_id ? telemetry.telemetry : undefined;
  const timelineTime = telemetry?.state === 'ready' ? telemetry.telemetry?.time_s : undefined;
  useEffect(() => setTimeIndex(0), [telemetry?.runId]);

  useShortcuts({ onRun, onStop, onFit });
  const aeroCircuit = workspace === 'simulate' && resultRun?.record?.study_id === 'aero_lap_race' && resultRun.record.status === 'completed' && telemetry?.state === 'ready' && telemetry.telemetry && telemetry.runId === resultRun.run_id
    ? circuitFromTelemetry(telemetry.telemetry, resultRun.record.claim_level)
    : null;

  const command = (label: string, action?: 'run' | 'stop' | 'sweep-1d' | 'sweep-2d' | 'optimizer-start' | 'assistant-explain') => {
    if (action === 'run') {
      onRun();
    } else if (action === 'stop') {
      onStop();
    } else if (action === 'sweep-1d' || action === 'sweep-2d') {
      const nextDimensions = action === 'sweep-1d' ? 1 : 2;
      setSweepDimensions(nextDimensions);
      log(`Sweep dimensions: ${nextDimensions}D`);
    } else if (action === 'optimizer-start') {
      const button = document.querySelector<HTMLButtonElement>('[data-testid="optimizer-start"]');
      if (button?.disabled || !button) log('Start optimizer is not available');
      else button.click();
    } else if (action === 'assistant-explain') {
      if (resultRun?.record && !assistantLoading) onExplain(); else log('Explain run is not available');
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
          onStudyChange={onStudyChangeFromShell}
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
            content={workspace === 'setup' ? <div className="fu-setup-view"><div className="fu-setup-vehicle-area"><VehicleView3D vehicle={selectedVehicle} loadModel={vehicleClient?.getVehicleModel} modelVersion={modelVersion} createRenderer={createRenderer3D} onError={(message) => log(`3D vehicle error: ${message}`)} /></div><div className="fu-setup-side"><VehiclePanel vehicles={vehicles} selectedId={selectedVehicleId} loading={vehiclesLoading} error={vehiclesError} busy={vehicleBusy} onSelect={onSelectVehicle} onImport={(file) => void onImportVehicle(file)} onUploadModel={(file) => void onUploadVehicleModel(file)} onExport={() => void onExportVehicle()} /><SetupsPanel study={study} setups={setups} loading={setupsLoading} error={setupsError} canSave={Object.keys(validation.errors).length === 0} saving={saving} onSave={(name) => void onSaveSetup(name)} onLoad={onLoadSetup} /></div></div> : workspace === 'results' ? <ComparePanel runs={runs} compareRuns={compareClient?.compareRuns} getTelemetry={compareClient?.getTelemetry ?? runClient.getTelemetry} log={log} /> : workspace === 'circuit' ? (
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
            ) : workspace === 'simulate' && sweepVisible ? <SweepResultPanel result={sweep} error={sweepError} loading={sweepLoading} study={study} onClose={() => setSweepVisible(false)} /> : aeroCircuit && telemetry?.state === 'ready' ? <TrackMap corridor={aeroCircuit} telemetry={telemetry.telemetry} transform={transform} timeIndex={timeIndex} /> : undefined}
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
          onStudyChange={onStudyChangeFromShell}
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
          extra={workspace === 'simulate' ? <SweepPanel study={study} baseValues={validation.values} baseValid={Object.keys(validation.errors).length === 0} dimensions={sweepDimensions} onDimensionsChange={setSweepDimensions} busy={sweepLoading} onStart={onStartSweep} /> : workspace === 'ai-tune' ? <><OptimizerPanel study={study} baseValues={validation.values} baseValid={Object.keys(validation.errors).length === 0} result={optimizer} error={optimizerError} busy={optimizerLoading} onStart={onStartOptimizer} onApplyBest={(parameters) => { const next = Object.fromEntries(Object.entries(draft).map(([name, value]) => [name, parameters[name] === undefined ? value : String(parameters[name])])); setDraft(next); setApplied(next); setTouched(new Set()); log('Optimizer best applied'); }} /><AssistantPanel study={study} resultRun={resultRun?.record} response={assistant} explainedRunId={assistantRunId} error={assistantError} busy={assistantLoading} onExplain={onExplain} onApply={applyAssistantSuggestion} /><ChatPanel chat={chat} /></> : undefined}
        />
      </div>
      <StatusBar studyId={selectedStudyId} claim={study?.claim_level ?? 'Level-0'} statusText={statusText} activeRunId={activeRunId} runs={runs} />
    </main>
  );
}
