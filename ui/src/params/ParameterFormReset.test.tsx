import { act, cleanup, fireEvent, render, screen } from '@testing-library/react';
import { useLayoutEffect, useState, type Dispatch, type SetStateAction } from 'react';
import { afterEach, describe, expect, it } from 'vitest';
import type { Study } from '../api/types';
import { Shell } from '../shell/Shell';

const studies: Study[] = [
  { study_id: 'one', title: 'One', claim_level: 'Level-0', primary_metric: 'x', metrics: [], parameters: [{ name: 'mass', label: 'Mass', unit: 'kg', default: 800, minimum: 1, maximum: 1000, group: 'vehicle', description: 'Total mass' }] },
  { study_id: 'two', title: 'Two', claim_level: 'Level-0', primary_metric: 'x', metrics: [], parameters: [{ name: 'energy', label: 'Energy', unit: 'J', default: 12, minimum: 1, maximum: 20, group: 'energy', description: 'Energy' }] },
];

let setStudies: Dispatch<SetStateAction<Study[]>>;
let setSelectedStudyId: Dispatch<SetStateAction<string>>;

function Probe({ seen }: { seen: string[] }) {
  useLayoutEffect(() => {
    const el = document.querySelector<HTMLInputElement>('[data-testid="param-mass"]');
    if (el) seen.push(el.value);
  });
  return null;
}

function Harness({ initialStudies = studies, seen }: { initialStudies?: Study[]; seen: string[] }) {
  const [currentStudies, updateStudies] = useState(initialStudies);
  const [selectedStudyId, updateSelectedStudyId] = useState('one');
  setStudies = updateStudies;
  setSelectedStudyId = updateSelectedStudyId;
  return (
    <>
      <Shell studies={currentStudies} selectedStudyId={selectedStudyId} onStudyChange={updateSelectedStudyId} error={null} />
      <Probe seen={seen} />
    </>
  );
}

afterEach(cleanup);

describe('ParameterForm reset', () => {
  it('first commit with a study already shows its defaults', () => {
    const seen: string[] = [];
    render(<Harness initialStudies={[]} seen={seen} />);

    act(() => setStudies(studies));

    expect(seen.length).toBeGreaterThan(0);
    expect(seen.every((value) => value === '800')).toBe(true);
  });

  it('a refreshed studies array with the same id keeps edits and errors', () => {
    const seen: string[] = [];
    render(<Harness seen={seen} />);
    const input = screen.getByTestId('param-mass') as HTMLInputElement;

    fireEvent.change(input, { target: { value: '1e30' } });
    fireEvent.blur(input);
    expect(screen.getByTestId('param-error-mass')).toBeTruthy();

    act(() => setStudies(studies.map((study) => ({ ...study, parameters: study.parameters.map((parameter) => ({ ...parameter })) }))));

    expect((screen.getByTestId('param-mass') as HTMLInputElement).value).toBe('1e30');
    expect(screen.getByTestId('param-error-mass')).toBeTruthy();
  });

  it('switching study id still resets', () => {
    const seen: string[] = [];
    render(<Harness seen={seen} />);
    const input = screen.getByTestId('param-mass') as HTMLInputElement;

    fireEvent.change(input, { target: { value: '900' } });
    act(() => setSelectedStudyId('two'));
    expect((screen.getByTestId('param-energy') as HTMLInputElement).value).toBe('12');

    act(() => setSelectedStudyId('one'));
    expect((screen.getByTestId('param-mass') as HTMLInputElement).value).toBe('800');
    expect(screen.queryByTestId('param-error-mass')).toBeNull();
  });
});
