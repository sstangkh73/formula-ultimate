import { useState } from 'react';
import type { ProviderInfo, ProviderSettingsBody } from '../api/types';

// Base URLs of common providers that are not Anthropic, OpenAI or Gemini.
// The user still types the model name; model lists change too often to ship.
export const PROVIDER_PRESETS: { id: string; label: string; base_url: string; format: string }[] = [
  { id: 'deepseek', label: 'DeepSeek', base_url: 'https://api.deepseek.com', format: 'openai' },
  { id: 'groq', label: 'Groq', base_url: 'https://api.groq.com/openai/v1', format: 'openai' },
  { id: 'openrouter', label: 'OpenRouter', base_url: 'https://openrouter.ai/api/v1', format: 'openai' },
  { id: 'mistral', label: 'Mistral', base_url: 'https://api.mistral.ai/v1', format: 'openai' },
  { id: 'xai', label: 'xAI', base_url: 'https://api.x.ai/v1', format: 'openai' },
  { id: 'together', label: 'Together AI', base_url: 'https://api.together.xyz/v1', format: 'openai' },
  { id: 'ollama', label: 'Ollama (this computer)', base_url: 'http://localhost:11434/v1', format: 'openai' },
  { id: 'lmstudio', label: 'LM Studio (this computer)', base_url: 'http://localhost:1234/v1', format: 'openai' },
];

interface Props {
  providers: ProviderInfo[];
  saveProvider: (name: string, body: ProviderSettingsBody) => Promise<void>;
  deleteProvider: (name: string) => Promise<void>;
}

const emptyForm = { id: '', label: '', base_url: '', api_key: '', model: '', format: 'openai' };

function keyStatus(item: ProviderInfo) {
  if (item.key_source === 'app') return 'key saved in the app';
  if (item.key_source === 'environment') return 'key from the environment';
  return 'no key';
}

function message(reason: unknown) {
  return reason instanceof Error ? reason.message : String(reason);
}

export function ProviderSettings({ providers, saveProvider, deleteProvider }: Props) {
  const [keys, setKeys] = useState<Record<string, string>>({});
  const [form, setForm] = useState(emptyForm);
  const [editing, setEditing] = useState<ProviderInfo | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [note, setNote] = useState<string | null>(null);
  const builtins = providers.filter((item) => item.editable && !item.custom);
  const customs = providers.filter((item) => item.custom);

  const act = async (work: () => Promise<void>, done: string) => {
    setBusy(true); setError(null); setNote(null);
    try { await work(); setNote(done); return true; } catch (reason: unknown) { setError(message(reason)); return false; } finally { setBusy(false); }
  };

  const saveKey = async (name: string) => {
    const key = (keys[name] ?? '').trim();
    if (!key) { setError(`Paste a key for ${name} first`); return; }
    if (await act(() => saveProvider(name, { api_key: key }), `Saved the ${name} key.`)) setKeys((current) => ({ ...current, [name]: '' }));
  };

  const edit = (item: ProviderInfo) => {
    setEditing(item);
    setForm({ id: item.provider, label: item.label ?? item.provider, base_url: item.base_url ?? '', api_key: '', model: item.default_model ?? '', format: item.format ?? 'openai' });
    setError(null); setNote(null);
  };

  const preset = (id: string) => {
    const found = PROVIDER_PRESETS.find((item) => item.id === id);
    if (!found) return;
    setEditing(null);
    setForm({ ...emptyForm, id: found.id, label: found.label, base_url: found.base_url, format: found.format });
  };

  const saveCustom = async () => {
    const id = form.id.trim().toLowerCase();
    const body: ProviderSettingsBody = { label: form.label.trim() || id, base_url: form.base_url.trim(), model: form.model.trim(), format: form.format };
    const existing = customs.find((item) => item.provider === id);
    const urlChanged = !!existing && (existing.base_url ?? '').replace(/\/+$/, '') !== body.base_url!.replace(/\/+$/, '');
    let done = `Saved provider ${id}.`;
    if (form.api_key.trim()) body.api_key = form.api_key.trim();
    else if (!existing) body.api_key = '';
    else if (urlChanged) { body.api_key = ''; done += ' The saved key was cleared because the base URL changed; enter it again if the new host needs one.'; }
    if (await act(() => saveProvider(id, body), done)) { setForm(emptyForm); setEditing(null); }
  };

  return <details className="fu-provider-settings" data-testid="provider-settings">
    <summary>Providers &amp; API keys</summary>
    <p className="fu-provider-note">Keys are saved to the workbench <code>.env</code> file on this computer (plain text) and are loaded again next time. A saved key is never shown again.</p>
    {error && <div role="alert" data-testid="provider-settings-error">{error}</div>}
    {note && <div data-testid="provider-settings-note">{note}</div>}
    {builtins.map((item) => <div className="fu-provider-row" key={item.provider} data-testid={`provider-key-row-${item.provider}`}>
      <strong>{item.label ?? item.provider}</strong> <small data-testid={`provider-key-status-${item.provider}`}>{keyStatus(item)}</small>
      <input type="password" autoComplete="off" data-testid={`provider-key-input-${item.provider}`} aria-label={`${item.provider} API key`} placeholder="Paste API key" value={keys[item.provider] ?? ''} onChange={(event) => setKeys((current) => ({ ...current, [item.provider]: event.target.value }))} />
      <button type="button" data-testid={`provider-key-save-${item.provider}`} disabled={busy} onClick={() => void saveKey(item.provider)}>Save key</button>
      {item.key_source === 'app' && <button type="button" data-testid={`provider-key-remove-${item.provider}`} disabled={busy} onClick={() => void act(() => deleteProvider(item.provider), `Removed the saved ${item.provider} key.`)}>Remove key</button>}
    </div>)}
    <h3>Other providers (base URL)</h3>
    {customs.length === 0 && <p data-testid="custom-provider-empty">No custom provider yet.</p>}
    {customs.map((item) => <div className="fu-provider-row" key={item.provider} data-testid={`custom-provider-row-${item.provider}`}>
      <strong>{item.label ?? item.provider}</strong> <small>{item.provider} · {item.format} · {item.default_model || 'no model'} · {keyStatus(item)}{item.configured ? '' : ' · incomplete'}</small>
      <div><code>{item.base_url}</code></div>
      <button type="button" data-testid={`custom-provider-edit-${item.provider}`} disabled={busy} onClick={() => edit(item)}>Edit</button>
      <button type="button" data-testid={`custom-provider-remove-${item.provider}`} disabled={busy} onClick={() => void act(() => deleteProvider(item.provider), `Removed provider ${item.provider}.`)}>Remove</button>
    </div>)}
    <div className="fu-provider-form" data-testid="custom-provider-form">
      <label>Start from<select data-testid="custom-provider-preset" value="" onChange={(event) => preset(event.target.value)}><option value="">Choose a known provider…</option>{PROVIDER_PRESETS.map((item) => <option key={item.id} value={item.id}>{item.label}</option>)}</select></label>
      <label>Name (id)<input data-testid="custom-provider-id" value={form.id} disabled={!!editing} placeholder="deepseek" onChange={(event) => setForm({ ...form, id: event.target.value })} /></label>
      <label>Label<input data-testid="custom-provider-label" value={form.label} placeholder="DeepSeek" onChange={(event) => setForm({ ...form, label: event.target.value })} /></label>
      <label>Base URL<input data-testid="custom-provider-base-url" value={form.base_url} placeholder="https://api.example.com/v1" onChange={(event) => setForm({ ...form, base_url: event.target.value })} /></label>
      <label>API key<input type="password" autoComplete="off" data-testid="custom-provider-key" value={form.api_key} placeholder={editing ? 'Leave empty to keep the saved key' : 'Leave empty if the server needs no key'} onChange={(event) => setForm({ ...form, api_key: event.target.value })} /></label>
      <label>Model<input data-testid="custom-provider-model" value={form.model} placeholder="model name from the provider" onChange={(event) => setForm({ ...form, model: event.target.value })} /></label>
      <label>API format<select data-testid="custom-provider-format" value={form.format} onChange={(event) => setForm({ ...form, format: event.target.value })}><option value="openai">OpenAI chat completions</option><option value="anthropic">Anthropic Messages</option></select></label>
      <button type="button" data-testid="custom-provider-save" disabled={busy || !form.id.trim() || !form.base_url.trim() || !form.model.trim()} onClick={() => void saveCustom()}>{editing ? 'Save changes' : 'Add provider'}</button>
      {editing && <button type="button" data-testid="custom-provider-cancel" disabled={busy} onClick={() => { setEditing(null); setForm(emptyForm); }}>Cancel</button>}
    </div>
  </details>;
}
