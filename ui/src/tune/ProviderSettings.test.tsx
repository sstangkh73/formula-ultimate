import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { App } from '../App';
import type { ProviderInfo, ProviderSettingsBody, Study } from '../api/types';

afterEach(cleanup);
const study: Study = { study_id: 'study', title: 'Tune study', claim_level: 'Level-0', primary_metric: 'metric', metrics: [{ name: 'metric', label: 'Metric', unit: 's', direction: 'minimize' }], parameters: [{ name: 'mass', label: 'Mass', unit: 'kg', default: 10, minimum: 1, maximum: 100, group: 'vehicle', description: '' }] };
const base: ProviderInfo[] = [
  { provider: 'fake', configured: true, default_model: 'fake', key_env: [], editable: false },
  { provider: 'openai', configured: false, default_model: 'gpt-test', key_env: ['OPENAI_API_KEY'], editable: true, key_source: null, key_saved: false },
];
const deepseek: ProviderInfo = { provider: 'deepseek', label: 'DeepSeek', configured: true, default_model: 'deepseek-chat', key_env: ['FU_CUSTOM_DEEPSEEK_API_KEY'], custom: true, editable: true, base_url: 'https://api.deepseek.com', format: 'openai', key_source: 'app', key_saved: true };

function renderApp(client: Record<string, unknown>) {
  render(<App client={{ listStudies: async () => [study], listProviders: async () => base, ...client } as never} pollIntervalMs={0} />);
  fireEvent.click(screen.getByTestId('workspace-ai-tune'));
}

describe('Provider settings', () => {
  it('is hidden when the client cannot save settings', async () => {
    renderApp({});
    await waitFor(() => expect(screen.getByTestId('assistant-provider-select')).toBeTruthy());
    expect(screen.queryByTestId('provider-settings')).toBeNull();
  });

  it('saves a built-in key, clears the field and selects the provider', async () => {
    const saveProvider = vi.fn(async (name: string, body: ProviderSettingsBody) => base.map((row) => row.provider === name ? { ...row, configured: true, key_source: 'app' as const, key_saved: !!body.api_key } : row));
    renderApp({ saveProvider, deleteProvider: vi.fn() });
    await waitFor(() => expect(screen.getByTestId('provider-settings')).toBeTruthy());
    const input = screen.getByTestId('provider-key-input-openai') as HTMLInputElement;
    expect(input.type).toBe('password');
    fireEvent.change(input, { target: { value: ' sk-ui-334 ' } });
    fireEvent.click(screen.getByTestId('provider-key-save-openai'));
    await waitFor(() => expect(screen.getByTestId('provider-key-status-openai').textContent).toBe('key saved in the app'));
    expect(saveProvider).toHaveBeenCalledWith('openai', { api_key: 'sk-ui-334' });
    expect(input.value).toBe('');
    expect((screen.getByTestId('assistant-provider-select') as HTMLSelectElement).value).toBe('openai');
    expect(document.body.textContent).not.toContain('sk-ui-334');
  });

  it('adds a custom provider from a preset and shows it in the picker', async () => {
    const saveProvider = vi.fn(async () => [...base, { ...deepseek, label: 'DeepSeek' }]);
    renderApp({ saveProvider, deleteProvider: vi.fn() });
    await waitFor(() => expect(screen.getByTestId('custom-provider-form')).toBeTruthy());
    fireEvent.change(screen.getByTestId('custom-provider-preset'), { target: { value: 'deepseek' } });
    expect((screen.getByTestId('custom-provider-base-url') as HTMLInputElement).value).toBe('https://api.deepseek.com');
    expect((screen.getByTestId('custom-provider-save') as HTMLButtonElement).disabled).toBe(true);
    fireEvent.change(screen.getByTestId('custom-provider-model'), { target: { value: 'deepseek-chat' } });
    fireEvent.change(screen.getByTestId('custom-provider-key'), { target: { value: 'sk-ds' } });
    fireEvent.click(screen.getByTestId('custom-provider-save'));
    await waitFor(() => expect(screen.getByTestId('custom-provider-row-deepseek')).toBeTruthy());
    expect(saveProvider).toHaveBeenCalledWith('deepseek', { label: 'DeepSeek', base_url: 'https://api.deepseek.com', model: 'deepseek-chat', format: 'openai', api_key: 'sk-ds' });
    expect(screen.getByRole('option', { name: 'DeepSeek (custom)' })).toBeTruthy();
    expect((screen.getByTestId('assistant-provider-select') as HTMLSelectElement).value).toBe('deepseek');
  });

  it('keeps the key when editing, clears it on a URL change, and removes providers', async () => {
    const saveProvider = vi.fn(async (_name: string, _body: ProviderSettingsBody) => [...base, deepseek]);
    const deleteProvider = vi.fn(async () => base);
    renderApp({ listProviders: async () => [...base, deepseek], saveProvider, deleteProvider });
    await waitFor(() => expect(screen.getByTestId('custom-provider-row-deepseek')).toBeTruthy());
    fireEvent.click(screen.getByTestId('custom-provider-edit-deepseek'));
    expect((screen.getByTestId('custom-provider-id') as HTMLInputElement).disabled).toBe(true);
    fireEvent.click(screen.getByTestId('custom-provider-save'));
    await waitFor(() => expect(saveProvider).toHaveBeenCalledTimes(1));
    expect(saveProvider.mock.calls[0]).toEqual(['deepseek', { label: 'DeepSeek', base_url: 'https://api.deepseek.com', model: 'deepseek-chat', format: 'openai' }]);
    fireEvent.click(screen.getByTestId('custom-provider-edit-deepseek'));
    fireEvent.change(screen.getByTestId('custom-provider-base-url'), { target: { value: 'https://proxy.example.com/v1' } });
    fireEvent.click(screen.getByTestId('custom-provider-save'));
    await waitFor(() => expect(screen.getByTestId('provider-settings-note').textContent).toContain('cleared'));
    expect(saveProvider.mock.calls[1][1]).toMatchObject({ base_url: 'https://proxy.example.com/v1', api_key: '' });
    fireEvent.click(screen.getByTestId('custom-provider-remove-deepseek'));
    await waitFor(() => expect(screen.getByTestId('custom-provider-empty')).toBeTruthy());
    expect(deleteProvider).toHaveBeenCalledWith('deepseek');
  });

  it('shows server validation errors', async () => {
    const saveProvider = vi.fn(async (_name: string, _body: ProviderSettingsBody): Promise<ProviderInfo[]> => { throw new Error('HTTP 422: base_url: plain http:// is allowed only for localhost'); });
    renderApp({ saveProvider, deleteProvider: vi.fn() });
    await waitFor(() => expect(screen.getByTestId('custom-provider-form')).toBeTruthy());
    fireEvent.change(screen.getByTestId('custom-provider-id'), { target: { value: 'groq' } });
    fireEvent.change(screen.getByTestId('custom-provider-base-url'), { target: { value: 'http://api.groq.com' } });
    fireEvent.change(screen.getByTestId('custom-provider-model'), { target: { value: 'm' } });
    fireEvent.click(screen.getByTestId('custom-provider-save'));
    await waitFor(() => expect(screen.getByTestId('provider-settings-error').textContent).toContain('localhost'));
    expect(saveProvider.mock.calls[0][1]).toMatchObject({ api_key: '' });
  });
});
