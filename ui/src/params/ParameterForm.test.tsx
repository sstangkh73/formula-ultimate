import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, describe, expect, it } from 'vitest';
import { App } from '../App';
import type { Study } from '../api/types';

afterEach(cleanup);
const studies: Study[] = [
  { study_id: 'one', title: 'One', claim_level: 'Level-0', primary_metric: 'x', metrics: [], parameters: [{ name: 'mass', label: 'Mass', unit: 'kg', default: 800, minimum: 1, maximum: 1000, group: 'vehicle', description: 'Total mass' }] },
  { study_id: 'two', title: 'Two', claim_level: 'Level-0', primary_metric: 'x', metrics: [], parameters: [{ name: 'energy', label: 'Energy', unit: 'J', default: 12, minimum: 1, maximum: 20, group: 'energy', description: 'Energy' }] },
];

describe('ParameterForm', () => {
  it('renders units, validates drafts, cancels, applies, and resets on study switch', async () => {
    render(<App client={{ listStudies: async () => studies }} />);
    await waitFor(() => expect(screen.getByTestId('param-mass')).toBeTruthy());
    expect(screen.getByTestId('unit-mass').textContent).toBe('kg');
    const input = screen.getByTestId('param-mass') as HTMLInputElement;
    fireEvent.change(input, { target: { value: '1e30' } });
    fireEvent.blur(input);
    expect(screen.getByTestId('param-error-mass')).toBeTruthy();
    expect(screen.getByTestId('run-button').hasAttribute('disabled')).toBe(true);
    fireEvent.change(input, { target: { value: '900' } });
    expect(screen.queryByTestId('param-error-mass')).toBeNull();
    expect(screen.getByTestId('run-button').hasAttribute('disabled')).toBe(false);
    fireEvent.change(input, { target: { value: '950' } });
    fireEvent.click(screen.getByTestId('params-cancel'));
    expect(input.value).toBe('800');
    fireEvent.change(input, { target: { value: '900' } });
    fireEvent.click(screen.getByTestId('params-ok'));
    fireEvent.change(input, { target: { value: '950' } });
    fireEvent.click(screen.getByTestId('params-cancel'));
    expect(input.value).toBe('900');
    fireEvent.change(screen.getByTestId('study-select'), { target: { value: 'two' } });
    expect((screen.getByTestId('param-energy') as HTMLInputElement).value).toBe('12');
  });

  it('shows an invalid value immediately when OK is pressed and does not apply it', async () => {
    render(<App client={{ listStudies: async () => studies }} />);
    await waitFor(() => expect(screen.getByTestId('param-mass')).toBeTruthy());
    await waitFor(() => expect((screen.getByTestId('param-mass') as HTMLInputElement).value).toBe('800'));
    const input = screen.getByTestId('param-mass') as HTMLInputElement;
    fireEvent.change(input, { target: { value: '1e30' } });
    fireEvent.click(screen.getByTestId('params-ok'));
    expect(screen.getByTestId('param-error-mass')).toBeTruthy();
    fireEvent.click(screen.getByTestId('params-cancel'));
    expect(input.value).toBe('800');
  });

  it('logs applied parameters in the Console tab', async () => {
    render(<App client={{ listStudies: async () => studies }} />);
    await waitFor(() => expect(screen.getByTestId('param-mass')).toBeTruthy());
    await waitFor(() => expect((screen.getByTestId('param-mass') as HTMLInputElement).value).toBe('800'));
    fireEvent.click(screen.getByTestId('params-ok'));
    fireEvent.click(screen.getByTestId('tab-console'));
    await waitFor(() => {
      expect(
        Array.from(document.querySelectorAll('.fu-console-line')).some((line) => line.textContent?.includes('Parameters applied')),
      ).toBe(true);
    });
  });
});
