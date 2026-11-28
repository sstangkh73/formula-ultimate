import { describe, expect, it, vi } from 'vitest';
import { ApiError, createApiClient, pollUntilTerminal } from './client';

function fakeFetch(body: unknown = {}) {
  const response = { ok: true, json: async () => body, text: async () => JSON.stringify(body) } as Response;
  const fetchImpl = vi.fn(async () => response);
  return { fetchImpl, response };
}

describe('API client', () => {
  it('builds GET and POST requests', async () => {
    const { fetchImpl } = fakeFetch([]); const client = createApiClient('', fetchImpl);
    await client.listStudies(); expect(fetchImpl).toHaveBeenCalledWith('/api/studies', {});
    await client.createRun({ study_id: 'full_race', parameters: {}, seed: 1 });
    const calls = fetchImpl.mock.calls as unknown as [string, RequestInit][];
    const init = calls[1][1];
    expect(init.method).toBe('POST'); expect(init.headers).toEqual({ 'Content-Type': 'application/json' }); expect(init.body).toBe(JSON.stringify({ study_id: 'full_race', parameters: {}, seed: 1 }));
  });
  it('applies prefixes and encodes paths and query ids', async () => {
    const { fetchImpl } = fakeFetch([]); const client = createApiClient('http://test', fetchImpl);
    await client.getRun('a/b'); await client.compareRuns(['x', 'y z']);
    const calls = fetchImpl.mock.calls as unknown as [string, RequestInit][];
    expect(calls[0][0]).toBe('http://test/api/runs/a%2Fb'); expect(calls[1][0]).toBe('http://test/api/compare?run_ids=x,y%20z');
    await client.explainRun('r1'); expect(calls[2][1].body).toBe('{"run_id":"r1"}');
  });
  it('surfaces HTTP details and network failures', async () => {
    const response = { ok: false, status: 422, text: async () => '{"detail":"commanded_tractive_force_n: out of bounds"}' } as Response;
    try { await createApiClient('', vi.fn(async () => response)).listStudies(); expect(false).toBe(true); } catch (error: unknown) {
      expect(error).toBeInstanceOf(ApiError); expect((error as ApiError).status).toBe(422); expect((error as ApiError).message).toContain('commanded_tractive_force_n');
    }
    const plain = { ok: false, status: 500, text: async () => 'server down' } as Response;
    try { await createApiClient('', vi.fn(async () => plain)).listStudies(); expect(false).toBe(true); } catch (error: unknown) {
      expect(error).toBeInstanceOf(ApiError); expect((error as ApiError).detail).toBe('server down');
    }
    const network = new Error('offline'); await expect(createApiClient('', vi.fn(async () => { throw network; })).listStudies()).rejects.toBe(network);
  });
});

describe('pollUntilTerminal', () => {
  it('returns the terminal record', async () => {
    const statuses = ['queued', 'running', 'completed']; let calls = 0;
    const result = await pollUntilTerminal(async () => ({ status: statuses[calls++] }), { intervalMs: 1 });
    expect(result.status).toBe('completed'); expect(calls).toBe(3);
  });
  it('times out and aborts', async () => {
    await expect(pollUntilTerminal(async () => ({ status: 'running' }), { intervalMs: 1, timeoutMs: 20 })).rejects.toThrow('timeout');
    const controller = new AbortController(); controller.abort(); await expect(pollUntilTerminal(async () => ({ status: 'running' }), { signal: controller.signal })).rejects.toMatchObject({ name: 'AbortError' });
  });
});
