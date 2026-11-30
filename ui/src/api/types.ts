export type Direction = 'minimize' | 'maximize';
export type RunStatus = 'queued' | 'running' | 'completed' | 'failed' | 'invalid';

export interface Health { status: string; service?: string; version?: string; claim_level?: string; [key: string]: unknown }
export interface MetricSpec { name: string; label: string; unit: string; direction: Direction }
export interface ParameterSpec { name: string; label: string; unit: string; default: number; minimum: number; maximum: number; group: string; description: string }
export interface Study { study_id: string; title: string; model?: string; model_version?: string; claim_level: string; description?: string; known_limits?: string[]; primary_metric: string; metrics: MetricSpec[]; parameters: ParameterSpec[] }
export interface Circuit { circuit_id: string; name: string; lap_length_m: number; race_laps: number; country?: string; turns?: number; has_centreline?: boolean; [key: string]: unknown }
export interface Corridor { corridor_id: string; closed_loop: boolean; points: [number, number][]; length_m?: number; claim_level?: string; [key: string]: unknown }
export interface RunRecord { run_id: string; study_id: string; status: RunStatus; outcome?: string; parameters?: Record<string, number>; seed?: number; metrics?: Record<string, number | null | string>; residuals?: Record<string, number | null | string | (number | null | string)[]> | null; claim_level?: string; replay?: Record<string, unknown>; result_sha256?: string; error?: string | null; [key: string]: unknown }
export interface RunSummary { run_id: string; study_id: string; status: RunStatus; [key: string]: unknown }
export interface TelemetryChannel { unit: string; values: Array<number | null> }
export interface Telemetry { time_s: number[]; channels: Record<string, TelemetryChannel>; downsampled?: boolean; source_point_count?: number }
export interface CompareResult {
  metrics: Record<string, { unit: string; direction?: Direction; values: Array<number | null>; delta_from_first: Array<number | null> }>;
  study_id?: string;
  claim_level?: string;
  primary_metric?: string;
  run_ids?: string[];
  statuses?: string[];
  parameters?: Record<string, { unit: string; values: Array<number | null>; delta_from_first: Array<number | null> }>;
}
export interface Setup { setup_id?: string; name: string; study_id: string; parameters: Record<string, number>; [key: string]: unknown }
export interface Vehicle { vehicle_id: string; name: string; description?: string; study_id: string; parameters: Record<string, number>; builtin: boolean; has_model: boolean; claim_level?: string; vehicle_sha256?: string; [key: string]: unknown }
export interface VehicleFile { format: string; format_version: number; name: string; description?: string; study_id: string; parameters: Record<string, number> }
export interface SweepRequest { study_id: string; base_parameters: Record<string, number>; axes: { name: string; values: number[] }[]; seed: number }
export interface SweepPoint {
  index?: number;
  parameters: Record<string, number>;
  run_id: string;
  status: RunStatus;
  outcome?: string;
  metric_value: number | null;
  error?: string | null;
  result_sha256?: string;
}
export interface SweepResult {
  sweep_id?: string;
  study_id?: string;
  title?: string;
  status: string;
  metric: string;
  metric_unit?: string;
  direction?: Direction;
  claim_level?: string;
  base_parameters?: Record<string, number>;
  axes?: { name: string; unit: string; values: number[] }[];
  seed?: number;
  created_at?: string;
  counts?: Record<string, number>;
  point_count?: number;
  best?: { index: number; run_id: string; parameters: Record<string, number>; metric_value: number } | null;
  points: SweepPoint[];
  [key: string]: unknown;
}
export interface OptimizationRequest { study_id: string; base_parameters: Record<string, number>; variables: { name: string; minimum: number; maximum: number }[]; budget: number; seed: number }
export interface OptimizationResult { optimization_id?: string; status: string; metric: string; metric_unit?: string; direction: Direction; claim_level?: string; budget?: number; error?: string | null; baseline: { index?: number; run_id?: string; parameters: Record<string, number>; metric_value: number | null } | null; best: { index?: number; parameters: Record<string, number>; metric_value: number | null; run_id: string } | null; evaluations: { index?: number; phase?: string; parameters: Record<string, number>; metric_value: number | null; run_id: string; status?: string; error?: string }[]; [key: string]: unknown }
export interface AssistantSuggestion { parameter: string; value: number; rationale: string }
export interface AssistantResponse { provider: string; model?: string | null; text: string; suggestions: AssistantSuggestion[]; evidence_note?: string }
export interface ProviderInfo { provider: string; configured: boolean; default_model: string; key_env: string[]; label?: string; selected?: boolean; custom?: boolean; editable?: boolean; base_url?: string; format?: string; key_source?: 'app' | 'environment' | null; key_saved?: boolean }
export interface ProviderSettingsBody { api_key?: string; label?: string; base_url?: string; model?: string; format?: string }
export interface ChatMessage { role: 'user' | 'assistant'; content: string }
export interface ChatToolCall { name: string; arguments: Record<string, unknown>; result?: unknown; error?: string }
export interface ChatRequest { messages: ChatMessage[]; provider?: string; model?: string; max_tool_calls?: number; max_runs?: number }
export interface ChatResponse { provider: string; model: string | null; reply: string; claim_level: string; tool_calls: ChatToolCall[]; runs_started: string[]; limits: { max_tool_calls: number; max_runs: number } }

export const TERMINAL_STATUSES: RunStatus[] = ['completed', 'failed', 'invalid'];
export function isTerminal(status: string): status is RunStatus { return TERMINAL_STATUSES.includes(status as RunStatus); }
