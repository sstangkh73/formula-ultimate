import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, describe, expect, it } from 'vitest';
import { App } from '../App';
import type { Study } from '../api/types';

afterEach(cleanup);

const studies: Study[] = [
  {
    study_id: 'full_race',
    title: 'Full race',
    claim_level: 'Level-0 run',
    primary_metric: 'race_time_s',
    metrics: [],
    parameters: [
      {
        name: 'mass_kg',
        label: 'Mass',
        unit: 'kg',
        default: 800,
        minimum: 1,
        maximum: 1000,
        group: 'vehicle',
        description: 'Total mass',
      },
    ],
  },
  {
    study_id: 'corridor_lap',
    title: 'Corridor lap',
    claim_level: 'Level-0 run',
    primary_metric: 'lap_time_s',
    metrics: [],
    parameters: [
      {
        name: 'energy_j',
        label: 'Energy',
        unit: 'J',
        default: 100000,
        minimum: 1,
        maximum: 1000000,
        group: 'energy',
        description: 'Onboard energy',
      },
    ],
  },
];

const renderApp = () => render(<App client={{ listStudies: async () => studies }} />);

describe('CAD shell', () => {
  it('renders the complete shell and viewport svg', async () => {
    renderApp();
    await waitFor(() => expect(screen.getByTestId('study-select')).toBeTruthy());
    const testIds = [
      'app-menu', 'quick-access', 'workspace-switcher', 'ribbon', 'browser-tree',
      'viewport', 'view-cube', 'nav-bar', 'property-panel', 'bottom-panel',
      'tab-telemetry', 'tab-residuals', 'tab-console', 'tab-replay', 'timeline', 'status-bar',
    ];
    for (const id of testIds) {
      expect(screen.getByTestId(id)).toBeTruthy();
    }
    expect(screen.getByTestId('viewport').querySelector('svg')).toBeTruthy();
  });

  it('switches workspace ribbons and keeps simulate as default', async () => {
    renderApp();
    await waitFor(() => {
      expect(screen.getByTestId('workspace-simulate').getAttribute('aria-pressed')).toBe('true');
    });
    const before = screen.getByTestId('ribbon').textContent;
    fireEvent.click(screen.getByTestId('workspace-setup'));
    expect(screen.getByTestId('workspace-setup').getAttribute('aria-pressed')).toBe('true');
    expect(screen.getByTestId('ribbon').textContent).not.toBe(before);
    expect(screen.getAllByTestId('ribbon-group').length).toBeGreaterThan(0);
    expect(screen.getByTestId('ribbon').querySelector('[data-testid="run-button"]')).toBeNull();
  });

  it('selects bottom tabs and logs commands', async () => {
    renderApp();
    await waitFor(() => expect(screen.getByTestId('study-select')).toBeTruthy());
    fireEvent.click(screen.getByTestId('tab-residuals'));
    expect(screen.getByRole('tabpanel').textContent).toMatch(/residual/i);
    fireEvent.click(screen.getByTestId('workspace-setup'));
    fireEvent.click(screen.getByRole('button', { name: 'New study' }));
    fireEvent.click(screen.getByTestId('tab-console'));
    expect(screen.getByRole('tabpanel').textContent).toMatch(/not available yet/i);
  });

  it('handles shortcuts without stealing input focus', async () => {
    renderApp();
    await waitFor(() => expect(screen.getByTestId('study-select')).toBeTruthy());
    fireEvent.keyDown(document.body, { key: 'r' });
    fireEvent.keyDown(screen.getByTestId('study-select'), { key: 'r' });
    fireEvent.click(screen.getByTestId('tab-console'));
    const runLines = Array.from(document.querySelectorAll('.fu-console-line')).filter((line) =>
      line.textContent?.includes('Run requested'),
    );
    expect(runLines).toHaveLength(1);
  });

  it('stops once and closes the menu on Escape', async () => {
    renderApp();
    await waitFor(() => expect(screen.getByTestId('study-select')).toBeTruthy());
    fireEvent.click(screen.getByRole('button', { name: /File/ }));
    expect(screen.getByRole('menu')).toBeTruthy();
    fireEvent.keyDown(document.body, { key: 'Escape' });
    fireEvent.click(screen.getByTestId('tab-console'));
    expect(screen.queryByRole('menu')).toBeNull();
    const stopLines = Array.from(document.querySelectorAll('.fu-console-line')).filter((line) =>
      line.textContent?.includes('Stop requested'),
    );
    expect(stopLines).toHaveLength(1);
  });

  it('selects tree studies and collapses folders', async () => {
    renderApp();
    await waitFor(() => expect(screen.getByRole('treeitem', { name: 'Full race' })).toBeTruthy());
    fireEvent.click(screen.getByRole('treeitem', { name: 'Corridor lap' }));
    expect((screen.getByTestId('study-select') as HTMLSelectElement).value).toBe('corridor_lap');
    fireEvent.click(screen.getByRole('treeitem', { name: /Studies/ }));
    expect(screen.queryByRole('treeitem', { name: 'Full race' })).toBeNull();
  });

  it('resizes splitters with keyboard and clamps them', async () => {
    renderApp();
    await waitFor(() => expect(screen.getByTestId('study-select')).toBeTruthy());
    const splitter = screen.getByRole('separator', { name: 'Browser width' });
    fireEvent.keyDown(splitter, { key: 'ArrowRight' });
    expect(splitter.getAttribute('data-size')).toBe('236');
    for (let i = 0; i < 20; i += 1) {
      fireEvent.keyDown(splitter, { key: 'ArrowRight' });
    }
    expect(Number(splitter.getAttribute('data-size'))).toBe(420);
  });

  it('changes view cube and navigation transform', async () => {
    renderApp();
    await waitFor(() => expect(screen.getByTestId('study-select')).toBeTruthy());
    fireEvent.click(screen.getByRole('button', { name: 'View TOP' }));
    expect(screen.getByText('View: TOP')).toBeTruthy();
    const svg = screen.getByTestId('viewport').querySelector('g')!;
    fireEvent.click(screen.getByRole('button', { name: 'Zoom in' }));
    expect(svg.getAttribute('transform')).toContain('1.25');
    fireEvent.click(screen.getByRole('button', { name: 'Fit' }));
    expect(svg.getAttribute('transform')).toBe('translate(0 0) scale(1)');
  });

  it('resets the viewport transform when the f shortcut is pressed', async () => {
    renderApp();
    await waitFor(() => expect(screen.getByTestId('study-select')).toBeTruthy());
    const svg = screen.getByTestId('viewport').querySelector('g')!;
    fireEvent.click(screen.getByRole('button', { name: 'Zoom in' }));
    expect(svg.getAttribute('transform')).toContain('1.25');
    fireEvent.keyDown(document.body, { key: 'f' });
    expect(svg.getAttribute('transform')).toBe('translate(0 0) scale(1)');
  });

  it('lists selected study parameters and units', async () => {
    renderApp();
    await waitFor(() => expect(screen.getByText('Mass')).toBeTruthy());
    expect(screen.getByText('kg')).toBeTruthy();
    fireEvent.change(screen.getByTestId('study-select'), { target: { value: 'corridor_lap' } });
    expect(screen.getByText('J')).toBeTruthy();
  });
});
