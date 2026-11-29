import { describe, expect, it, vi } from 'vitest';
import { ApiError, createApiClient } from './client';
import type { Vehicle } from './types';

const vehicle: Vehicle = { vehicle_id: 'v', name: 'V', study_id: 'aero_lap_race', parameters: {}, builtin: false, has_model: true };

describe('vehicle API client', () => {
  it('uses the vehicle endpoints and raw model bytes', async () => {
    const bytes = new Uint8Array([1, 2, 3]).buffer;
    const fetchImpl = vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
      const url = String(input);
      if (url.endsWith('/model') && init?.method !== 'PUT') return new Response(bytes, { status: 200 });
      if (url.endsWith('/export')) return Response.json({ format: 'formula-ultimate-vehicle', format_version: 1, name: 'V', study_id: 'aero_lap_race', parameters: {} });
      if (url.endsWith('/api/vehicles')) return Response.json([vehicle]);
      return Response.json(vehicle, { status: 200 });
    });
    const client = createApiClient('/root', fetchImpl);
    expect(await client.listVehicles()).toEqual([vehicle]);
    expect(await client.getVehicle('v')).toEqual(vehicle);
    expect(await client.exportVehicle('v')).toMatchObject({ name: 'V' });
    const model = await client.getVehicleModel('v');
    expect(Array.from(new Uint8Array(model))).toEqual([1, 2, 3]);
    await client.uploadVehicleModel('v', bytes);
    const upload = fetchImpl.mock.calls.at(-1);
    expect(upload?.[1]?.method).toBe('PUT');
    expect((upload?.[1]?.headers as Record<string, string>)['Content-Type']).toBe('model/gltf-binary');
    const run = client.createRun({ study_id: 'aero_lap_race', parameters: {}, seed: 1, vehicle_id: 'v' });
    await run;
    expect(JSON.parse(String(fetchImpl.mock.calls.at(-1)?.[1]?.body))).toMatchObject({ vehicle_id: 'v' });
  });
  it('raises ApiError for a missing model', async () => {
    const fetchImpl = vi.fn(async () => new Response(JSON.stringify({ detail: 'missing' }), { status: 404, headers: { 'Content-Type': 'application/json' } }));
    await expect(createApiClient('', fetchImpl).getVehicleModel('missing')).rejects.toMatchObject({ status: 404, detail: 'missing' });
    await expect(createApiClient('', fetchImpl).getVehicleModel('missing')).rejects.toBeInstanceOf(ApiError);
  });
});
