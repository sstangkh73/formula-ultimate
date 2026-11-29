import { useCallback, useEffect, useRef, useState } from 'react';
import type { ChatMessage, ChatResponse, ProviderInfo, ProviderSettingsBody, RunRecord } from '../api/types';

export type ChatTranscriptEntry =
  | { kind: 'user'; content: string }
  | { kind: 'assistant'; response: ChatResponse }
  | { kind: 'note'; content: string };

export interface UseChatOptions {
  listProviders?: () => Promise<ProviderInfo[]>;
  saveProvider?: (name: string, body: ProviderSettingsBody) => Promise<ProviderInfo[]>;
  deleteProvider?: (name: string) => Promise<ProviderInfo[]>;
  chat?: (body: { messages: ChatMessage[]; provider?: string; model?: string; max_runs?: number }, signal?: AbortSignal) => Promise<ChatResponse>;
  getRun?: (id: string) => Promise<RunRecord>;
  onRunsStarted: (records: RunRecord[]) => void;
  log: (message: string) => void;
  confirm?: (message: string) => boolean;
}

const fallbackProvider: ProviderInfo = { provider: 'fake', configured: true, default_model: 'fake', key_env: [] };

export function useChat({ listProviders, saveProvider: saveProviderRequest, deleteProvider: deleteProviderRequest, chat, getRun, onRunsStarted, log, confirm = window.confirm }: UseChatOptions) {
  const [providers, setProviders] = useState<ProviderInfo[]>([]);
  const [providerError, setProviderError] = useState<string | null>(null);
  const [provider, setProvider] = useState('fake');
  const [model, setModel] = useState('');
  const [maxRuns, setMaxRunsState] = useState(5);
  const [input, setInput] = useState('');
  const [transcript, setTranscript] = useState<ChatTranscriptEntry[]>([]);
  const [pending, setPending] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const controllerRef = useRef<AbortController | null>(null);
  const mountedRef = useRef(true);
  const requestGeneration = useRef(0);

  useEffect(() => {
    mountedRef.current = true;
    let active = true;
    if (listProviders) {
      void listProviders().then((loaded) => {
        if (!active) return;
        setProviders(loaded);
        const selected = loaded.find((item) => item.configured && item.provider !== 'fake')?.provider ?? loaded.find((item) => item.provider === 'fake')?.provider ?? 'fake';
        setProvider(selected);
      }).catch((reason: unknown) => {
        if (!active) return;
        const message = reason instanceof Error ? reason.message : String(reason);
        setProviderError(message);
        setProviders([fallbackProvider]);
        setProvider('fake');
        log(message);
      });
    } else {
      setProviders([fallbackProvider]);
    }
    return () => { active = false; mountedRef.current = false; requestGeneration.current += 1; controllerRef.current?.abort(); };
  }, [listProviders, log]);

  const applyProviders = useCallback((loaded: ProviderInfo[], prefer?: string) => {
    setProviders(loaded);
    setProviderError(null);
    setProvider((current) => {
      const usable = (name?: string) => !!name && loaded.some((item) => item.provider === name && item.configured);
      if (usable(prefer)) return prefer!;
      if (usable(current)) return current;
      return loaded.find((item) => item.configured && item.provider !== 'fake')?.provider ?? 'fake';
    });
  }, []);

  const saveProvider = useCallback(async (name: string, body: ProviderSettingsBody) => {
    if (!saveProviderRequest) throw new Error('Saving provider settings is not available');
    const loaded = await saveProviderRequest(name, body);
    if (!mountedRef.current) return;
    applyProviders(loaded, name);
    log(`Saved assistant provider settings for ${name}`);
  }, [applyProviders, log, saveProviderRequest]);

  const deleteProvider = useCallback(async (name: string) => {
    if (!deleteProviderRequest) throw new Error('Removing provider settings is not available');
    const loaded = await deleteProviderRequest(name);
    if (!mountedRef.current) return;
    applyProviders(loaded);
    log(`Removed saved assistant provider settings for ${name}`);
  }, [applyProviders, deleteProviderRequest, log]);

  const setMaxRuns = useCallback((value: number | string) => {
    const parsed = typeof value === 'number' ? value : Number(value);
    setMaxRunsState(Number.isFinite(parsed) ? Math.max(0, Math.min(50, Math.trunc(parsed))) : 0);
  }, []);

  const stop = useCallback(() => {
    if (!controllerRef.current) return;
    requestGeneration.current += 1;
    controllerRef.current.abort();
    controllerRef.current = null;
    setPending(false);
    setTranscript((current) => [...current, { kind: 'note', content: 'Stopped; runs already started on the server keep running.' }]);
    log('Stopped chat request; runs already started on the server keep running.');
  }, [log]);

  const send = useCallback(() => {
    const content = input.trim();
    if (!content || !chat || pending) return;
    if (maxRuns > 20 && !confirm(`This request may start up to ${maxRuns} runs. Continue?`)) {
      log('Chat request cancelled by confirmation prompt');
      return;
    }
    const userEntry: ChatTranscriptEntry = { kind: 'user', content };
    const history = [...transcript, userEntry];
    const messages: ChatMessage[] = history.filter((entry): entry is Extract<ChatTranscriptEntry, { kind: 'user' | 'assistant' }> => entry.kind !== 'note').map((entry) => entry.kind === 'user' ? { role: 'user', content: entry.content } : { role: 'assistant', content: entry.response.reply });
    const controller = new AbortController();
    controllerRef.current = controller;
    const generation = requestGeneration.current + 1;
    requestGeneration.current = generation;
    setTranscript(history);
    setInput('');
    setError(null);
    setPending(true);
    void chat({ messages, provider, ...(model.trim() ? { model: model.trim() } : {}), max_runs: maxRuns }, controller.signal).then(async (response) => {
      if (!mountedRef.current || controller.signal.aborted || requestGeneration.current !== generation) return;
      setTranscript((current) => [...current, { kind: 'assistant', response }]);
      const records: RunRecord[] = [];
      for (const id of response.runs_started) {
        if (getRun) {
          try { records.push(await getRun(id)); } catch (reason: unknown) { log(`Failed to fetch AI run ${id}: ${reason instanceof Error ? reason.message : String(reason)}`); }
        }
        log(`AI started run ${id}`);
      }
      if (records.length) onRunsStarted(records);
    }).catch((reason: unknown) => {
      if (!mountedRef.current || controller.signal.aborted || requestGeneration.current !== generation || (reason instanceof Error && reason.name === 'AbortError')) return;
      const message = reason instanceof Error ? reason.message : String(reason);
      setError(message);
      log(message);
    }).finally(() => {
      if (mountedRef.current && requestGeneration.current === generation) { controllerRef.current = null; setPending(false); }
    });
  }, [chat, confirm, getRun, input, log, maxRuns, model, onRunsStarted, pending, provider, transcript]);

  return { providers, providerError, provider, model, maxRuns, input, transcript, pending, error, setProvider, setModel, setMaxRuns, setInput, send, stop, saveProvider, deleteProvider, canEditProviders: !!saveProviderRequest };
}
