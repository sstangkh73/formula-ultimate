import { act, cleanup, fireEvent, render, screen } from '@testing-library/react';
import { useState } from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { Timeline } from './Timeline';

afterEach(cleanup);
afterEach(() => vi.useRealTimers());

describe('Timeline', () => {
  it('disables controls without samples', () => { render(<Timeline index={0} onIndexChange={vi.fn()} />); expect(screen.getByLabelText('Play').hasAttribute('disabled')).toBe(true); expect(screen.getByLabelText('Timeline position').hasAttribute('disabled')).toBe(true); expect(screen.getByTestId('timeline-time').textContent).toBe('t = 0.0 s'); });
  it('clamps stepping and slider changes', () => {
    function Wrapper() { const [index, setIndex] = useState(0); return <Timeline timeS={[1, 2, 3]} index={index} onIndexChange={setIndex} />; }
    render(<Wrapper />); fireEvent.click(screen.getByLabelText('Step back')); expect(screen.getByTestId('timeline-time').textContent).toContain('1.0'); fireEvent.change(screen.getByLabelText('Timeline position'), { target: { value: '2' } }); expect(screen.getByTestId('timeline-time').textContent).toContain('3.0'); fireEvent.click(screen.getByLabelText('Step forward')); expect(screen.getByTestId('timeline-time').textContent).toContain('3.0');
  });
  it('plays with fake timers and stops at the end', () => { vi.useFakeTimers(); function Wrapper() { const [index, setIndex] = useState(0); return <Timeline timeS={[0, 1, 2]} index={index} onIndexChange={setIndex} playIntervalMs={10} />; } render(<Wrapper />); fireEvent.click(screen.getByLabelText('Play')); act(() => { vi.advanceTimersByTime(30); }); expect(screen.getByTestId('timeline-time').textContent).toContain('2.0'); expect(screen.getByLabelText('Play')).toBeTruthy(); });
});
