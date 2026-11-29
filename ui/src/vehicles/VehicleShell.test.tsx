import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { App } from '../App';
import type { RunRecord, Study, Telemetry, Vehicle } from '../api/types';

afterEach(cleanup);

const otherStudy: Study = { study_id: 'other', title: 'Other', claim_level: 'Level-0', primary_metric: 'metric', metrics: [], parameters: [{ name: 'other', label: 'Other', unit: 'm', default: 1, minimum: 0, maximum: 2, group: 'g', description: '' }] };
const aeroStudy: Study = { study_id: 'aero_lap_race', title: 'Aero lap race', claim_level: 'Level-0', primary_metric: 'lap_time_s', metrics: [], parameters: [
  { name: 'downforce_area_m2', label: 'Downforce', unit: 'm²', default: 1, minimum: 0, maximum: 4, group: 'aero', description: '' },
  { name: 'fuel_load_l', label: 'Fuel', unit: 'L', default: 20, minimum: 0, maximum: 100, group: 'fuel', description: '' },
] };
const vehicle: Vehicle = { vehicle_id: 'demo_vehicle', name: 'Demo Vehicle', description: 'Demo', study_id: 'aero_lap_race', parameters: { downforce_area_m2: 2, fuel_load_l: 30 }, builtin: true, has_model: true, claim_level: 'Level-0' };
const telemetry: Telemetry = { time_s: [0, 1], channels: { x_m: { unit: 'm', values: [0, 1] }, y_m: { unit: 'm', values: [0, 1] }, speed_mps: { unit: 'm/s', values: [1, 2] } } };

function renderApp(overrides: Record<string, unknown> = {}) {
  const queued: RunRecord = { run_id: 'run', study_id: 'aero_lap_race', status: 'queued', parameters: { downforce_area_m2: 2, fuel_load_l: 30 }, seed: 0 };
  const client = { listStudies: async () => [otherStudy, aeroStudy], listVehicles: async () => [vehicle], getVehicleModel: async () => { throw new Error('model unavailable'); }, createRun: vi.fn(async () => queued), getRun: vi.fn(async () => ({ ...queued, status: 'completed' as const })), getTelemetry: vi.fn(async () => telemetry), ...overrides };
  const renderer = { setSize: vi.fn(), setPixelRatio: vi.fn(), render: vi.fn(), dispose: vi.fn() };
  render(<App client={client as never} pollIntervalMs={1} createRenderer3D={() => renderer} />);
  return { client };
}

describe('vehicle Shell integration', () => {
  it('selects a vehicle, carries its parameters into a run, and shows the telemetry map', async () => {
    const { client } = renderApp();
    fireEvent.click(await screen.findByTestId('workspace-setup'));
    await waitFor(() => expect(screen.getByTestId('vehicle-select')).toBeTruthy());
    fireEvent.change(screen.getByTestId('vehicle-select'), { target: { value: 'demo_vehicle' } });
    expect(screen.getByTestId('vehicle-name').textContent).toContain('Demo');
    fireEvent.click(screen.getByTestId('workspace-simulate'));
    await waitFor(() => expect((screen.getByTestId('param-downforce_area_m2') as HTMLInputElement).value).toBe('2'));
    fireEvent.click(screen.getByTestId('run-button'));
    await waitFor(() => expect(client.createRun).toHaveBeenCalledWith(expect.objectContaining({ vehicle_id: 'demo_vehicle' })));
    await waitFor(() => expect(screen.getByTestId('track-map')).toBeTruthy());
  });

  it('imports, uploads a model, and exports a vehicle', async () => {
    const imported = { ...vehicle, vehicle_id: 'imported', name: 'Imported', builtin: false, has_model: false };
    const createVehicle = vi.fn(async () => imported);
    const uploadVehicleModel = vi.fn(async () => ({ ...imported, has_model: true }));
    const exportVehicle = vi.fn(async () => ({ format: 'formula-ultimate-vehicle', format_version: 1, name: 'Imported', study_id: imported.study_id, parameters: imported.parameters }));
    const createObjectURL = vi.spyOn(URL, 'createObjectURL').mockReturnValue('blob:vehicle');
    const revokeObjectURL = vi.spyOn(URL, 'revokeObjectURL').mockImplementation(() => undefined);
    const anchorClick = vi.spyOn(HTMLAnchorElement.prototype, 'click').mockImplementation(() => undefined);
    renderApp({ createVehicle, uploadVehicleModel, exportVehicle });
    fireEvent.click(await screen.findByTestId('workspace-setup'));
    fireEvent.change(screen.getByTestId('vehicle-import-file'), { target: { files: [new File(['{}'], 'vehicle.json')] } });
    await waitFor(() => expect(screen.getByTestId('vehicle-name').textContent).toContain('Imported'));
    fireEvent.change(screen.getByTestId('vehicle-model-file'), { target: { files: [new File(['glb'], 'vehicle.glb')] } });
    await waitFor(() => expect(uploadVehicleModel).toHaveBeenCalledWith('imported', expect.any(ArrayBuffer)));
    fireEvent.click(screen.getByTestId('vehicle-export'));
    await waitFor(() => expect(exportVehicle).toHaveBeenCalledWith('imported'));
    expect(anchorClick).toHaveBeenCalled(); expect(createObjectURL).toHaveBeenCalled(); expect(revokeObjectURL).toHaveBeenCalled();
    createObjectURL.mockRestore(); revokeObjectURL.mockRestore(); anchorClick.mockRestore();
  });

  it('deselects a vehicle when another study is chosen', async () => {
    const { client } = renderApp();
    fireEvent.click(await screen.findByTestId('workspace-setup'));
    fireEvent.change(await screen.findByTestId('vehicle-select'), { target: { value: 'demo_vehicle' } });
    fireEvent.change(screen.getByTestId('study-select'), { target: { value: 'other' } });
    fireEvent.click(screen.getByTestId('run-button'));
    await waitFor(() => expect(client.createRun).toHaveBeenCalledWith(expect.not.objectContaining({ vehicle_id: expect.anything() })));
  });
});
