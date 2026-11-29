import type { Telemetry } from '../api/types';
import { buildPath, valueRange } from './telemetry';

export function overlayChannels(telemetries: Telemetry[]): string[] {
  if (telemetries.length === 0) return [];
  const common = Object.keys(telemetries[0].channels).filter((channel) => telemetries.every((telemetry) => channel in telemetry.channels));
  return common.sort();
}

export function overlayPaths(
  telemetries: Telemetry[],
  channel: string,
  width: number,
  height: number,
): { paths: string[]; xRange: [number, number]; yRange: [number, number] } {
  let minimumTime = Infinity;
  let maximumTime = -Infinity;
  const values: Array<number | null> = [];
  for (const telemetry of telemetries) {
    for (const time of telemetry.time_s) {
      if (Number.isFinite(time)) {
        minimumTime = Math.min(minimumTime, time);
        maximumTime = Math.max(maximumTime, time);
      }
    }
    for (const value of telemetry.channels[channel]?.values ?? []) values.push(value);
  }
  const xRange: [number, number] = minimumTime === Infinity ? [-1, 1] : minimumTime === maximumTime ? [minimumTime - 1, maximumTime + 1] : [minimumTime, maximumTime];
  const yRange = valueRange(values);
  const paths = telemetries.map((telemetry) => {
    const valuesForChannel = telemetry.channels[channel]?.values;
    return valuesForChannel ? buildPath(telemetry.time_s, valuesForChannel, width, height, xRange, yRange) : '';
  });
  return { paths, xRange, yRange };
}
