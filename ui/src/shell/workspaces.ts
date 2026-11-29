import type { LucideIcon } from 'lucide-react';
import { Box, File, Gauge, Play, Sparkles, WandSparkles } from 'lucide-react';

export type WorkspaceId = 'setup' | 'circuit' | 'simulate' | 'results' | 'ai-tune';
export interface RibbonCommand {
  label: string;
  icon: LucideIcon;
  action?: 'run' | 'stop' | 'sweep-1d' | 'sweep-2d' | 'optimizer-start' | 'assistant-explain';
}

export interface RibbonGroup {
  caption: string;
  commands: RibbonCommand[];
}

export const workspaceDefinitions: Record<WorkspaceId, { label: string; groups: RibbonGroup[] }> = {
  setup: {
    label: 'SETUP',
    groups: [
      {
        caption: 'Study',
        commands: [
          { label: 'New study', icon: File },
          { label: 'Duplicate', icon: Box },
        ],
      },
      {
        caption: 'Vehicle',
        commands: [
          { label: 'Mass', icon: Gauge },
          { label: 'Energy', icon: Gauge },
          { label: 'Thermal', icon: Gauge },
        ],
      },
      {
        caption: 'Setups',
        commands: [
          { label: 'Save setup', icon: File },
          { label: 'Load setup', icon: File },
        ],
      },
    ],
  },
  circuit: {
    label: 'CIRCUIT',
    groups: [
      { caption: 'Catalogue', commands: [{ label: 'Circuits', icon: Box }, { label: 'Corridors', icon: Box }] },
      { caption: 'Map', commands: [{ label: 'Fit view', icon: Box }, { label: 'Speed colour', icon: Gauge }] },
    ],
  },
  simulate: {
    label: 'SIMULATE',
    groups: [
      {
        caption: 'Run',
        commands: [
          { label: 'Run ▶', icon: Play, action: 'run' },
          { label: 'Stop ■', icon: Box, action: 'stop' },
        ],
      },
      {
        caption: 'Sweep',
        commands: [
          { label: '1D sweep', icon: Gauge, action: 'sweep-1d' },
          { label: '2D sweep', icon: Gauge, action: 'sweep-2d' },
        ],
      },
    ],
  },
  results: {
    label: 'RESULTS',
    groups: [
      { caption: 'Compare', commands: [{ label: 'Compare runs', icon: Box }, { label: 'Overlay', icon: Box }] },
      {
        caption: 'Export',
        commands: [
          { label: 'Telemetry CSV', icon: File },
          { label: 'Replay metadata', icon: File },
        ],
      },
    ],
  },
  'ai-tune': {
    label: 'AI TUNE',
    groups: [
      { caption: 'Optimizer', commands: [{ label: 'Start optimizer', icon: WandSparkles, action: 'optimizer-start' }] },
      { caption: 'Assistant', commands: [{ label: 'Explain run', icon: Sparkles, action: 'assistant-explain' }] },
    ],
  },
};
