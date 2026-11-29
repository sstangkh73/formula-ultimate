import { cleanup, render, screen } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { TrackView3D, type Renderer3D } from './TrackView3D';

afterEach(cleanup);

const corridor = { corridor_id: 'c1', closed_loop: false, length_m: 10, points: [[0, 0], [10, 0]] as [number, number][] };
const props = { corridor, face: 'FRONT' as const, zoom: 1, panX: 0, timeIndex: 0 };

function factory() {
  const renders: Array<{ cameraX: number }> = [];
  const renderer: Renderer3D = { setSize: vi.fn(), setPixelRatio: vi.fn(), render: vi.fn((_scene, camera) => renders.push({ cameraX: camera.position.x })), dispose: vi.fn() };
  return { renderer, renders, createRenderer: vi.fn(() => renderer) };
}

describe('TrackView3D', () => {
  it('renders, rerenders on face changes, records camera changes, and disposes', () => {
    const fake = factory();
    const { rerender, unmount } = render(<TrackView3D {...props} createRenderer={fake.createRenderer} />);
    expect(screen.getByTestId('track-view-3d')).toBeTruthy(); expect(fake.renderer.render).toHaveBeenCalled();
    const count = fake.renders.length;
    rerender(<TrackView3D {...props} face="RIGHT" createRenderer={fake.createRenderer} />);
    expect(fake.renders.length).toBeGreaterThan(count); expect(fake.renders.at(-1)?.cameraX).toBeGreaterThan(0);
    unmount(); expect(fake.renderer.dispose).toHaveBeenCalledTimes(1);
  });
  it('shows renderer errors and reports them once', () => {
    const onError = vi.fn();
    render(<TrackView3D {...props} createRenderer={() => { throw new Error('no WebGL'); }} onError={onError} />);
    expect(screen.getByTestId('view3d-unavailable').textContent).toContain('no WebGL'); expect(onError).toHaveBeenCalledTimes(1);
  });
});
