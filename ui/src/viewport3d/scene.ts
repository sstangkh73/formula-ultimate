import type { Telemetry } from '../api/types';
import { finiteRange, speedColour, speedSegments, type Bounds } from '../circuit/geometry';

export type ViewFace = 'TOP' | 'FRONT' | 'RIGHT';
export interface CameraPose {
  position: [number, number, number];
  target: [number, number, number];
  up: [number, number, number];
}

const finite = (value: number | null | undefined): value is number => typeof value === 'number' && Number.isFinite(value);

export function cameraPose(face: ViewFace, bounds: Bounds, zoom: number, panX: number): CameraPose {
  const span = Math.max(bounds.maxX - bounds.minX, bounds.maxY - bounds.minY, 1);
  const safeZoom = Math.max(zoom, Number.EPSILON);
  const distance = 1.6 * span / safeZoom;
  const metresPerPixel = span / 800;
  const centreX = (bounds.minX + bounds.maxX) / 2;
  const centreY = (bounds.minY + bounds.maxY) / 2;
  let screenRight: [number, number] = [1, 0];
  let positionOffset: [number, number, number] = [0, 0, distance];
  let up: [number, number, number] = [0, 1, 0];
  if (face === 'FRONT') {
    const angle = 35 * Math.PI / 180;
    positionOffset = [0, -distance * Math.cos(angle), distance * Math.sin(angle)];
    up = [0, 0, 1];
  } else if (face === 'RIGHT') {
    const angle = 35 * Math.PI / 180;
    positionOffset = [distance * Math.cos(angle), 0, distance * Math.sin(angle)];
    screenRight = [0, 1];
    up = [0, 0, 1];
  }
  const pan = -panX * metresPerPixel / safeZoom;
  const target: [number, number, number] = [centreX + screenRight[0] * pan, centreY + screenRight[1] * pan, 0];
  return { target, position: [target[0] + positionOffset[0], target[1] + positionOffset[1], positionOffset[2]], up };
}

function colourToRgb(colour: string): [number, number, number] {
  const hex = colour.match(/^#([\da-f]{6})$/i);
  if (hex) return [0, 2, 4].map((index) => Number.parseInt(hex[1].slice(index, index + 2), 16) / 255) as [number, number, number];
  const rgb = colour.match(/^rgb\(\s*([\d.]+)\s*,\s*([\d.]+)\s*,\s*([\d.]+)\s*\)$/i);
  if (rgb) return [1, 2, 3].map((index) => Number(rgb[index]) / 255) as [number, number, number];
  return [0.41, 0.72, 1];
}

export function pathSegmentArrays(x: (number | null)[], y: (number | null)[], speed: (number | null)[] | undefined, z: number): { positions: Float32Array; colours: Float32Array; segmentCount: number } {
  const segments = speed ? speedSegments(x, y, speed) : speedSegments(x, y, x.map(() => 0));
  const range = speed ? finiteRange(speed) : null;
  const positions = new Float32Array(segments.length * 6);
  const colours = new Float32Array(segments.length * 6);
  segments.forEach((segment, index) => {
    positions.set([segment.x1, segment.y1, z, segment.x2, segment.y2, z], index * 6);
    const rgb = colourToRgb(speed && range ? speedColour(segment.speed, range.min, range.max) : '#69b7ff');
    colours.set([...rgb, ...rgb], index * 6);
  });
  return { positions, colours, segmentCount: segments.length };
}

export function carSample(telemetry: Telemetry | undefined, index: number): { x: number; y: number } | null {
  const x = telemetry?.channels.x_m?.values[index];
  const y = telemetry?.channels.y_m?.values[index];
  return finite(x) && finite(y) ? { x, y } : null;
}
