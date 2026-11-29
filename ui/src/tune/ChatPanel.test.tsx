import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { App } from '../App';
import type { ChatRequest, ChatResponse, ProviderInfo, RunRecord, Study } from '../api/types';

afterEach(cleanup);
const study: Study = { study_id: 'study', title: 'Tune study', claim_level: 'Level-0', primary_metric: 'metric', metrics: [{ name: 'metric', label: 'Metric', unit: 's', direction: 'minimize' }], parameters: [{ name: 'mass', label: 'Mass', unit: 'kg', default: 10, minimum: 1, maximum: 100, group: 'vehicle', description: '' }] };
const providers: ProviderInfo[] = [{ provider: 'fake', configured: true, default_model: 'fake', key_env: [] }, { provider: 'openai', configured: false, default_model: 'gpt-test', key_env: ['OPENAI_API_KEY'] }];
const response = (reply: string, runs_started: string[] = []): ChatResponse => ({ provider: 'fake', model: 'fake', reply, claim_level: 'Level-0', tool_calls: [{ name: 'inspect', arguments: { value: 1 }, result: { ok: true } }, { name: 'fail', arguments: {}, error: 'nope' }], runs_started, limits: { max_tool_calls: 12, max_runs: 5 } });
function renderApp(client: Record<string, unknown> = {}) { return render(<App client={{ listStudies: async () => [study], listProviders: async () => providers, ...client } as never} pollIntervalMs={0} />); }
function openChat() { fireEvent.click(screen.getByTestId('workspace-ai-tune')); }

describe('AI chat panel', () => {
  it('loads providers and disables unconfigured options', async () => {
    renderApp(); openChat();
    await waitFor(() => expect(screen.getByTestId('assistant-provider-select')).toBeTruthy());
    expect(screen.getByRole('option', { name: 'fake' })).toBeTruthy();
    const option = screen.getByRole('option', { name: 'openai (set OPENAI_API_KEY)' }) as HTMLOptionElement;
    expect(option.disabled).toBe(true);
  });

  it('sends the transcript settings and renders replies and tool calls', async () => {
    let body: ChatRequest | undefined;
    const chat = vi.fn(async (next: ChatRequest) => { body = next; return response('hello'); });
    renderApp({ chat }); openChat();
    await waitFor(() => expect(screen.getByTestId('assistant-provider-select')).toBeTruthy());
    fireEvent.change(screen.getByTestId('assistant-max-runs'), { target: { value: '7' } });
    fireEvent.change(screen.getByTestId('assistant-chat-input'), { target: { value: 'Hi' } });
    fireEvent.click(screen.getByTestId('assistant-chat-send'));
    await waitFor(() => expect(screen.getByTestId('assistant-chat-reply').textContent).toBe('hello'));
    expect(body).toMatchObject({ messages: [{ role: 'user', content: 'Hi' }], provider: 'fake', max_runs: 7 });
    expect(screen.getByTestId('assistant-chat-provider').textContent).toContain('Provider: fake');
    expect(screen.getByTestId('assistant-chat-claim').textContent).toBe('Level-0');
    expect(screen.getAllByTestId('tool-call-card')).toHaveLength(2);
    expect(screen.getByTestId('tool-call-error').textContent).toBe('nope');
  });

  it('fetches started runs and deduplicates them in history', async () => {
    const run: RunRecord = { run_id: 'ai-run', study_id: 'study', status: 'completed', seed: 1, parameters: {} };
    const chat = vi.fn(async () => response('hello', ['ai-run']));
    const getRun = vi.fn(async () => run);
    renderApp({ chat, getRun }); openChat();
    await waitFor(() => expect(screen.getByTestId('assistant-provider-select')).toBeTruthy());
    for (const text of ['one', 'two']) { fireEvent.change(screen.getByTestId('assistant-chat-input'), { target: { value: text } }); fireEvent.click(screen.getByTestId('assistant-chat-send')); await waitFor(() => expect(screen.getAllByTestId('assistant-chat-message')).toHaveLength(text === 'one' ? 1 : 2)); }
    fireEvent.click(screen.getByTestId('workspace-simulate'));
    await waitFor(() => expect(screen.getAllByTestId('run-item')).toHaveLength(1));
    expect(getRun).toHaveBeenCalledTimes(2);
  });

  it('handles stop and confirmation refusal', async () => {
    let resolve!: (value: ChatResponse) => void;
    const chat = vi.fn((_body: ChatRequest, signal?: AbortSignal) => new Promise<ChatResponse>((res) => { resolve = res; signal?.addEventListener('abort', () => undefined); }));
    renderApp({ chat }); openChat();
    await waitFor(() => expect(screen.getByTestId('assistant-provider-select')).toBeTruthy());
    fireEvent.change(screen.getByTestId('assistant-chat-input'), { target: { value: 'wait' } }); fireEvent.click(screen.getByTestId('assistant-chat-send')); fireEvent.click(screen.getByTestId('assistant-chat-stop'));
    expect(screen.getByTestId('assistant-chat-note').textContent).toContain('Stopped');
    expect(screen.queryByTestId('assistant-chat-reply')).toBeNull();
    (window.confirm as unknown as ReturnType<typeof vi.fn>) = vi.fn(() => false);
    fireEvent.change(screen.getByTestId('assistant-max-runs'), { target: { value: '25' } }); fireEvent.change(screen.getByTestId('assistant-chat-input'), { target: { value: 'no' } }); fireEvent.click(screen.getByTestId('assistant-chat-send'));
    expect(chat).toHaveBeenCalledTimes(1);
    resolve?.(response('late'));
  });

  it('shows chat and provider-load failures and includes prior assistant history', async () => {
    const chat = vi.fn().mockRejectedValueOnce(new Error('bad chat')).mockResolvedValueOnce(response('second'));
    renderApp({ listProviders: async () => { throw new Error('provider down'); }, chat }); openChat();
    await waitFor(() => expect(screen.getByTestId('assistant-chat-error').textContent).toContain('provider down'));
    fireEvent.change(screen.getByTestId('assistant-chat-input'), { target: { value: 'first' } }); fireEvent.click(screen.getByTestId('assistant-chat-send'));
    await waitFor(() => expect(screen.getByTestId('assistant-chat-error').textContent).toContain('bad chat'));
    fireEvent.change(screen.getByTestId('assistant-chat-input'), { target: { value: 'second' } }); fireEvent.click(screen.getByTestId('assistant-chat-send'));
    await waitFor(() => expect(chat).toHaveBeenCalledTimes(2));
    expect(chat.mock.calls[1][0].messages).toContainEqual({ role: 'user', content: 'first' });
  });
});
