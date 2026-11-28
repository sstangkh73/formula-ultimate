import { cleanup, render, screen, waitFor } from '@testing-library/react';
import { afterEach, describe, expect, it } from 'vitest';
import { App } from './App';
import type { Study } from './api/types';

afterEach(cleanup);
const studies: Study[] = [
  { study_id: 'full_race', title: 'Full race', claim_level: 'Level-0 run', primary_metric: 'race_time_s', metrics: [], parameters: [] },
  { study_id: 'corridor_lap', title: 'Corridor lap', claim_level: 'Level-0 run', primary_metric: 'lap_time_s', metrics: [], parameters: [] },
];

describe('App', () => {
  it('loads studies into the select and claim badge', async () => {
    render(<App client={{ listStudies: async () => studies }} />);
    await waitFor(() => expect(screen.getAllByRole('option')).toHaveLength(2));
    expect((screen.getByTestId('study-select') as HTMLSelectElement).value).toBe('full_race');
    expect(screen.getByTestId('study-select').querySelector('option[value="full_race"]')?.textContent).toBe('Full race');
    expect(screen.getByTestId('study-select').querySelector('option[value="corridor_lap"]')?.textContent).toBe('Corridor lap');
    expect(screen.getByTestId('claim-badge').textContent).toContain('Level-0');
  });
  it('shows API errors', async () => {
    render(<App client={{ listStudies: async () => { throw new Error('boom'); } }} />);
    await waitFor(() => expect(screen.getByRole('alert').textContent).toContain('boom'));
  });
});
