import type { AssistantResponse, ChatRequest, ChatResponse, Circuit, CompareResult, Corridor, Health, OptimizationRequest, OptimizationResult, ProviderInfo, ProviderSettingsBody, RunRecord, RunSummary, Setup, Study, SweepRequest, SweepResult, Telemetry, Vehicle, VehicleFile } from './types';
import { isTerminal } from './types';

export class ApiError extends Error {
  constructor(public status: number, public detail: unknown) {
    super(`HTTP ${status}: ${typeof detail === 'string' ? detail : JSON.stringify(detail)}`);
    this.name = 'ApiError';
  }
}

export function createApiClient(baseUrl = '', fetchImpl: typeof fetch = fetch) {
  const request = async <T>(path: string, init: RequestInit = {}): Promise<T> => {
    const response = await fetchImpl(`${baseUrl}${path}`, init);
    if (!response.ok) {
      const text = await response.text();
      let detail: unknown = text;
      try { const parsed: unknown = JSON.parse(text); if (typeof parsed === 'object' && parsed !== null && 'detail' in parsed) detail = parsed.detail; } catch { /* raw text is the detail */ }
      throw new ApiError(response.status, detail);
    }
    return response.json() as Promise<T>;
  };
  const json = (method: string, body: unknown): RequestInit => ({ method, headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
  return {
    health: () => request<Health>('/api/health'),
    listStudies: () => request<Study[]>('/api/studies'),
    getStudy: (id: string) => request<Study>(`/api/studies/${encodeURIComponent(id)}`),
    listCircuits: () => request<Circuit[]>('/api/circuits'),
    listCorridors: () => request<Corridor[]>('/api/corridors'),
    listVehicles: () => request<Vehicle[]>('/api/vehicles'),
    getVehicle: (id: string) => request<Vehicle>(`/api/vehicles/${encodeURIComponent(id)}`),
    createVehicle: (file: VehicleFile) => request<Vehicle>('/api/vehicles', json('POST', file)),
    exportVehicle: (id: string) => request<VehicleFile>(`/api/vehicles/${encodeURIComponent(id)}/export`),
    uploadVehicleModel: (id: string, data: ArrayBuffer | Blob) => request<Vehicle>(`/api/vehicles/${encodeURIComponent(id)}/model`, { method: 'PUT', headers: { 'Content-Type': 'model/gltf-binary' }, body: data }),
    getVehicleModel: async (id: string): Promise<ArrayBuffer> => {
      const response = await fetchImpl(`${baseUrl}/api/vehicles/${encodeURIComponent(id)}/model`);
      if (!response.ok) {
        const text = await response.text();
        let detail: unknown = text;
        try { const parsed: unknown = JSON.parse(text); if (typeof parsed === 'object' && parsed !== null && 'detail' in parsed) detail = parsed.detail; } catch { /* raw text is the detail */ }
        throw new ApiError(response.status, detail);
      }
      return response.arrayBuffer();
    },
    createRun: (body: { study_id: string; parameters: Record<string, number>; seed: number; vehicle_id?: string }) => request<RunRecord>('/api/runs', json('POST', body)),
    listRuns: () => request<RunSummary[]>('/api/runs'),
    getRun: (id: string) => request<RunRecord>(`/api/runs/${encodeURIComponent(id)}`),
    getTelemetry: (id: string) => request<Telemetry>(`/api/runs/${encodeURIComponent(id)}/telemetry`),
    compareRuns: (ids: string[]) => request<CompareResult>(`/api/compare?run_ids=${ids.map(encodeURIComponent).join(',')}`),
    createSetup: (body: { name: string; study_id: string; parameters: Record<string, number> }) => request<Setup>('/api/setups', json('POST', body)),
    listSetups: () => request<Setup[]>('/api/setups'),
    createSweep: (body: SweepRequest) => request<SweepResult>('/api/sweeps', json('POST', body)),
    getSweep: (id: string) => request<SweepResult>(`/api/sweeps/${encodeURIComponent(id)}`),
    createOptimization: (body: OptimizationRequest) => request<OptimizationResult>('/api/optimizations', json('POST', body)),
    getOptimization: (id: string) => request<OptimizationResult>(`/api/optimizations/${encodeURIComponent(id)}`),
    explainRun: (runId: string) => request<AssistantResponse>('/api/assistant/explain', json('POST', { run_id: runId })),
    listProviders: () => request<ProviderInfo[]>('/api/assistant/providers'),
    saveProvider: (name: string, body: ProviderSettingsBody) => request<ProviderInfo[]>(`/api/assistant/providers/${encodeURIComponent(name)}`, json('PUT', body)),
    deleteProvider: (name: string) => request<ProviderInfo[]>(`/api/assistant/providers/${encodeURIComponent(name)}`, { method: 'DELETE' }),
    chat: (body: ChatRequest, signal?: AbortSignal) => request<ChatResponse>('/api/assistant/chat', { ...json('POST', body), signal }),
  };
}

export async function pollUntilTerminal(getter: () => Promise<{ status: string }>, options: { intervalMs?: number; timeoutMs?: number; signal?: AbortSignal } = {}): Promise<{ status: string }> {
  const { intervalMs = 500, timeoutMs = 600000, signal } = options;
  const started = Date.now();
  while (true) {
    if (signal?.aborted) { const error = new Error('aborted'); error.name = 'AbortError'; throw error; }
    const value = await getter();
    if (isTerminal(value.status)) return value;
    if (Date.now() - started >= timeoutMs) throw new Error('timeout');
    await new Promise<void>((resolve) => setTimeout(resolve, intervalMs));
  }
}

export const api = createApiClient();
