import { cleanup, render } from '@testing-library/react';
import { afterEach, describe, expect, it } from 'vitest';
import type { Study } from '../api/types';
import { Shell } from './Shell';

const studies: Study[] = [
  { study_id: 'one', title: 'One', claim_level: 'Level-0', primary_metric: 'x', metrics: [], parameters: [{ name: 'mass', label: 'Mass', unit: 'kg', default: 800, minimum: 1, maximum: 1000, group: 'vehicle', description: 'Total mass' }] },
];

afterEach(cleanup);

function workArea() {
  render(<Shell studies={studies} selectedStudyId="one" onStudyChange={() => {}} error={null} />);
  const el = document.querySelector<HTMLElement>('.fu-work-area');
  if (!el) throw new Error('work area not rendered');
  const tracks = el.style.gridTemplateColumns.match(/minmax\([^)]*\)|\S+/g) ?? [];
  return { el, tracks, children: Array.from(el.children) };
}

describe('work-area grid', () => {
  it('column template has one track per child', () => {
    const { tracks, children } = workArea();
    expect(children).toHaveLength(5);
    expect(tracks).toHaveLength(children.length);
  });

  it('centre column sits on the only flexible track, panels on px tracks', () => {
    const { tracks, children } = workArea();
    const flexible = tracks.flatMap((track, index) => (track.includes('fr') ? [index] : []));
    const centre = children.findIndex((child) => child.classList.contains('fu-center-column'));
    expect(flexible).toEqual([centre]);
    expect(tracks[centre]).toMatch(/^minmax\(0(px)?, 1fr\)$/);
    expect(tracks[0]).toMatch(/^\d+px$/);
    expect(tracks[tracks.length - 1]).toMatch(/^\d+px$/);
    expect(children[0].getAttribute('data-testid')).toBe('browser-tree');
    expect(children[children.length - 1].getAttribute('data-testid')).toBe('property-panel');
  });
});
