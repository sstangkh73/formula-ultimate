import type { ProviderInfo } from '../api/types';
import { ProviderSettings } from './ProviderSettings';
import type { useChat } from './useChat';

function formatResult(result: unknown) {
  const text = JSON.stringify(result, null, 2) ?? 'null';
  return text.length > 4000 ? `${text.slice(0, 4000)}…` : text;
}

function optionLabel(item: ProviderInfo) {
  if (item.custom) return `${item.label ?? item.provider} (${item.configured ? 'custom' : 'custom, incomplete'})`;
  return item.configured ? item.provider : `${item.provider} (set ${item.key_env.join(' or ')})`;
}

export function ChatPanel({ chat }: { chat: ReturnType<typeof useChat> }) {
  const selected = chat.providers.find((item) => item.provider === chat.provider);
  const disabled = !chat.input.trim() || chat.pending;
  return <section className="fu-chat-panel" data-testid="assistant-chat">
    <h2>AI chat</h2>
    <label>Provider<select data-testid="assistant-provider-select" value={chat.provider} onChange={(event) => chat.setProvider(event.target.value)}>{chat.providers.map((item) => <option key={item.provider} value={item.provider} disabled={!item.configured}>{optionLabel(item)}</option>)}</select></label>
    {selected && <div data-testid="assistant-provider-hint">Default model: {selected.default_model}</div>}
    {chat.canEditProviders && <ProviderSettings providers={chat.providers} saveProvider={chat.saveProvider} deleteProvider={chat.deleteProvider} />}
    {(chat.providerError || chat.error) && <div role="alert" data-testid="assistant-chat-error">{[chat.providerError && `Providers: ${chat.providerError}`, chat.error].filter(Boolean).join(' · ')}</div>}
    <label>Model<input data-testid="assistant-model-input" value={chat.model} placeholder={selected?.default_model} onChange={(event) => chat.setModel(event.target.value)} /></label>
    <label>Max runs per request<input type="number" data-testid="assistant-max-runs" min={0} max={50} value={chat.maxRuns} onChange={(event) => chat.setMaxRuns(event.target.value)} /></label>
    <div className="fu-chat-transcript">{chat.transcript.map((entry, index) => entry.kind === 'user' ? <article data-testid="assistant-chat-user" key={index}>{entry.content}</article> : entry.kind === 'note' ? <p data-testid="assistant-chat-note" key={index}>{entry.content}</p> : <article data-testid="assistant-chat-message" key={index}><div data-testid="assistant-chat-provider">Provider: {entry.response.provider}{entry.response.model ? ` · Model: ${entry.response.model}` : ''}</div><p data-testid="assistant-chat-reply">{entry.response.reply}</p><small data-testid="assistant-chat-claim">{entry.response.claim_level}</small>{entry.response.tool_calls.map((call, callIndex) => <details data-testid="tool-call-card" key={callIndex}><summary>{call.name} {call.error ? 'error' : 'ok'}</summary><pre>{JSON.stringify(call.arguments, null, 2)}</pre>{call.error ? <div data-testid="tool-call-error">{call.error}</div> : <pre>{formatResult(call.result)}</pre>}</details>)}</article>)}</div>
    {chat.pending && <div data-testid="assistant-chat-pending">Waiting for the assistant…</div>}
    <textarea data-testid="assistant-chat-input" value={chat.input} onChange={(event) => chat.setInput(event.target.value)} onKeyDown={(event) => { if (event.key === 'Enter' && !event.shiftKey) { event.preventDefault(); chat.send(); } }} />
    <button type="button" data-testid="assistant-chat-send" disabled={disabled || !chat.providers.some((item) => item.provider === chat.provider && item.configured)} onClick={chat.send}>Send</button>
    <button type="button" data-testid="assistant-chat-stop" disabled={!chat.pending} onClick={chat.stop}>Stop</button>
  </section>;
}
