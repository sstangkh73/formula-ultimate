import { cleanup, render, screen, waitFor } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import type { Vehicle } from '../api/types';
import { VehicleView3D } from './VehicleView3D';

afterEach(cleanup);
const vehicle: Vehicle = { vehicle_id: 'v', name: 'V', study_id: 'aero_lap_race', parameters: {}, builtin: false, has_model: true };

describe('VehicleView3D', () => {
  it('keeps a placeholder and reports model loading errors', async () => {
    const renderer = { setSize: vi.fn(), setPixelRatio: vi.fn(), render: vi.fn(), dispose: vi.fn() };
    render(<VehicleView3D vehicle={vehicle} loadModel={async () => { throw new Error('bad model'); }} createRenderer={() => renderer} />);
    await waitFor(() => expect(screen.getByTestId('vehicle-3d-error')).toBeTruthy());
    expect(renderer.render).toHaveBeenCalled();
    expect(screen.getByTestId('vehicle-3d')).toBeTruthy();
  });
});
