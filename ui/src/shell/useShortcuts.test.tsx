import { cleanup, fireEvent, render } from '@testing-library/react';
import { useLayoutEffect } from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { useShortcuts } from './useShortcuts';

afterEach(cleanup);
const noop = () => {};

describe('useShortcuts', () => {
  it('uses callbacks from the latest committed render before passive effects run', () => {
    const calls: number[] = [];
    function Probe({ version }: { version: number }) {
      const onRun = () => calls.push(version);
      useShortcuts({ onRun, onStop: noop, onFit: noop });
      useLayoutEffect(() => {
        if (version === 2) window.dispatchEvent(new KeyboardEvent('keydown', { key: 'r' }));
      }, [version]);
      return null;
    }

    const { rerender } = render(<Probe version={1} />);
    rerender(<Probe version={2} />);

    expect(calls).toEqual([2]);
  });

  it('dispatches supported shortcuts', () => {
    const onRun = vi.fn();
    const onStop = vi.fn();
    const onFit = vi.fn();
    render(<Probe onRun={onRun} onStop={onStop} onFit={onFit} />);

    fireEvent.keyDown(document.body, { key: 'r' });
    fireEvent.keyDown(document.body, { key: 'Escape' });
    fireEvent.keyDown(document.body, { key: 'f' });

    expect(onRun).toHaveBeenCalledOnce();
    expect(onStop).toHaveBeenCalledOnce();
    expect(onFit).toHaveBeenCalledOnce();
  });

  it('ignores modified shortcuts and form targets', () => {
    const onRun = vi.fn();
    render(<Probe onRun={onRun} onStop={vi.fn()} onFit={vi.fn()} />);
    const input = document.createElement('input');
    document.body.append(input);

    fireEvent.keyDown(document.body, { key: 'r', ctrlKey: true });
    fireEvent.keyDown(input, { key: 'r' });

    expect(onRun).not.toHaveBeenCalled();
    input.remove();
  });

  it('removes the listener on unmount', () => {
    const onRun = vi.fn();
    const { unmount } = render(<Probe onRun={onRun} onStop={vi.fn()} onFit={vi.fn()} />);
    unmount();

    fireEvent.keyDown(document.body, { key: 'r' });

    expect(onRun).not.toHaveBeenCalled();
  });
});

function Probe({ onRun, onStop, onFit }: { onRun: () => void; onStop: () => void; onFit: () => void }) {
  useShortcuts({ onRun, onStop, onFit });
  return null;
}
