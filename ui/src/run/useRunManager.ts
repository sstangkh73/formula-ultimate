import { useCallback, useEffect, useRef, useState } from 'react';
import type { RunRecord, Telemetry } from '../api/types';
import { isTerminal } from '../api/types';
import { pollUntilTerminal } from '../api/client';

export type RunClient = {
  createRun?: (body: { study_id: string; parameters: Record<string, number>; seed: number; vehicle_id?: string }) => Promise<RunRecord>;
  getRun?: (id: string) => Promise<RunRecord>;
  getTelemetry?: (id: string) => Promise<Telemetry>;
};

export type RunEntry = {
  run_id: string;
  study_id: string;
  status: string;
  seed: number;
  parameters: Record<string, number>;
  error?: string | null;
  record?: RunRecord;
  watched: boolean;
};

export function useRunManager(client: RunClient, options: { pollIntervalMs?: number; log?: (msg: string) => void } = {}) {
  const [runs, setRuns] = useState<RunEntry[]>([]);
  const [activeRunId, setActiveRunId] = useState<string | null>(null);
  const [statusText, setStatusText] = useState('idle');
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const controllerRef = useRef<AbortController | null>(null);
  const busyRef = useRef(false);
  const stopRequestedRef = useRef(false);
  const mountedRef = useRef(true);
  const log = options.log ?? (() => undefined);
  const intervalMs = options.pollIntervalMs ?? 500;

  useEffect(() => () => {
    mountedRef.current = false;
    controllerRef.current?.abort();
  }, []);

  const updateEntry = useCallback((runId: string, record: RunRecord, signal?: AbortSignal) => {
    if (!mountedRef.current) return;
    setRuns((current) => current.map((entry) => entry.run_id === runId ? { ...entry, status: record.status, record, error: record.error } : entry));
    if (!signal?.aborted) {
      setStatusText(record.status);
    }
  }, []);

  const start = useCallback(async (studyId: string, parameters: Record<string, number>, seed: number, vehicleId?: string) => {
    if (busyRef.current) {
      log('A run is already in progress');
      return;
    }
    busyRef.current = true;
    stopRequestedRef.current = false;
    setBusy(true);
    if (!client.createRun) {
      setError('Run API not available');
      setStatusText('error');
      busyRef.current = false;
      setBusy(false);
      return;
    }
    setError(null);
    setStatusText('submitting');
    let controller: AbortController | null = null;
    try {
      const body = { study_id: studyId, parameters, seed, ...(vehicleId ? { vehicle_id: vehicleId } : {}) };
      const created = await client.createRun(body);
      if (!mountedRef.current) return;
      const entry: RunEntry = { run_id: created.run_id, study_id: created.study_id, status: created.status, seed: created.seed ?? seed, parameters, error: created.error, record: created, watched: true };
      const stopRequested = stopRequestedRef.current;
      if (stopRequested) {
        entry.watched = false;
      }
      setRuns((current) => [...current, entry]);
      if (stopRequested) {
        setStatusText('stopped watching (server run not cancelled)');
        busyRef.current = false;
        setBusy(false);
        stopRequestedRef.current = false;
        return;
      }
      setActiveRunId(created.run_id);
      setStatusText(created.status);
      log(`Run ${created.run_id} ${created.status}`);
      if (isTerminal(created.status)) {
        setActiveRunId(null);
        busyRef.current = false;
        setBusy(false);
        log(`Run ${created.run_id} ${created.status}${created.error ? `: ${created.error}` : ''}`);
        return;
      }
      if (!client.getRun) throw new Error('Run API not available');
      const pollController = new AbortController();
      controller = pollController;
      controllerRef.current = pollController;
      const finalRecord = await pollUntilTerminal(async () => {
        const record = await client.getRun!(created.run_id);
        updateEntry(created.run_id, record, pollController.signal);
        return record;
      }, { intervalMs, signal: pollController.signal }) as RunRecord;
      if (!mountedRef.current || pollController.signal.aborted) return;
      updateEntry(created.run_id, finalRecord, pollController.signal);
      setError(null);
      setStatusText(finalRecord.status);
      log(`Run ${created.run_id} ${finalRecord.status}${finalRecord.error ? `: ${finalRecord.error}` : ''}`);
      setActiveRunId(null);
      controllerRef.current = null;
      busyRef.current = false;
      setBusy(false);
    } catch (reason: unknown) {
      // A poll that was stopped must not touch the state of a newer run.
      if (!mountedRef.current || controller?.signal.aborted || (reason instanceof Error && reason.name === 'AbortError')) return;
      const message = reason instanceof Error ? reason.message : String(reason);
      setError(message);
      setStatusText('error');
      log(message);
      setActiveRunId(null);
      controllerRef.current = null;
      busyRef.current = false;
      setBusy(false);
    }
  }, [client, intervalMs, log, updateEntry]);

  const stop = useCallback(() => {
    if (!busyRef.current) return;
    if (!activeRunId) {
      stopRequestedRef.current = true;
      setStatusText('stopped watching (server run not cancelled)');
      return;
    }
    const runId = activeRunId;
    controllerRef.current?.abort();
    setRuns((current) => current.map((entry) => entry.run_id === runId ? { ...entry, watched: false } : entry));
    setStatusText('stopped watching (server run not cancelled)');
    log(`Stopped watching run ${runId}; the API has no cancel endpoint, so the server run continues`);
    setActiveRunId(null);
    busyRef.current = false;
    setBusy(false);
  }, [activeRunId, log]);

  const addExternalRun = useCallback((record: RunRecord) => {
    setRuns((current) => {
      const existing = current.find((entry) => entry.run_id === record.run_id);
      if (existing) return current.map((entry) => entry.run_id === record.run_id ? { ...entry, status: record.status, record, error: record.error } : entry);
      return [...current, { run_id: record.run_id, study_id: record.study_id, status: record.status, seed: record.seed ?? 0, parameters: record.parameters ?? {}, error: record.error, record, watched: false }];
    });
  }, []);

  return { runs, activeRunId, statusText, error, busy, start, stop, addExternalRun };
}
