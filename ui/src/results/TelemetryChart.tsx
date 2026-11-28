import { useMemo, useState, type MouseEvent } from 'react';
import type { Telemetry } from '../api/types';
import { buildPath, defaultChannels, formatValue, nearestIndex, valueRange } from './telemetry';

export function TelemetryChart({ telemetry, markers = [] }: { telemetry: Telemetry; markers?: number[] }) {
  const names = Object.keys(telemetry.channels);
  const [selected, setSelected] = useState(() => defaultChannels(names));
  const [cursor, setCursor] = useState<number | null>(null);
  const visibleSelection = useMemo(
    () => selected.filter((name) => name in telemetry.channels),
    [selected, telemetry.channels],
  );
  const visibleCursor = cursor !== null && cursor < telemetry.time_s.length ? cursor : null;
  const width = 600;
  const height = 80;
  const paths = useMemo(() => visibleSelection.map((name) => {
    const values = telemetry.channels[name]?.values ?? [];
    const range = valueRange(values);
    return {
      name,
      values,
      range,
      path: buildPath(
        telemetry.time_s,
        values,
        width,
        height,
        [telemetry.time_s[0], telemetry.time_s[telemetry.time_s.length - 1]],
        range,
      ),
    };
  }), [telemetry, visibleSelection]);
  if (telemetry.time_s.length === 0) return <div data-testid="telemetry-chart">Telemetry is empty.</div>;
  const end = telemetry.time_s[telemetry.time_s.length - 1];
  const xForTime = (time: number) => ((time - telemetry.time_s[0]) / ((end - telemetry.time_s[0]) || 1)) * width;
  const moveCursor = (event: MouseEvent<SVGSVGElement>) => {
    const rect = event.currentTarget.getBoundingClientRect();
    if (!rect.width) return;
    const time = telemetry.time_s[0] + ((event.clientX - rect.left) / rect.width) * (end - telemetry.time_s[0]);
    setCursor(nearestIndex(telemetry.time_s, time));
  };
  return (
    <div data-testid="telemetry-chart">
      <div className="fu-channel-toggles">
        {names.map((name) => (
          <label key={name}>
            <input
              type="checkbox"
              data-testid={`channel-toggle-${name}`}
              checked={selected.includes(name)}
              onChange={(event) => setSelected((current) => event.target.checked
                ? [...current, name]
                : current.filter((item) => item !== name))}
            />
            {name} {telemetry.channels[name].unit}
          </label>
        ))}
      </div>
      {telemetry.downsampled && <div>downsampled from {telemetry.source_point_count} points</div>}
      {paths.map(({ name, range, path }) => (
        <div className="fu-telemetry-strip" key={name}>
          <div className="fu-telemetry-label">
            {name} ({telemetry.channels[name].unit}) {formatValue(range[0])} / {formatValue(range[1])}
          </div>
          <svg
            data-testid={`telemetry-strip-${name}`}
            viewBox="0 0 600 80"
            preserveAspectRatio="none"
            width="100%"
            onMouseMove={moveCursor}
            onMouseLeave={() => undefined}
          >
            <rect width="600" height="80" fill="var(--fu-panel-alt)" />
            <path
              data-testid={`telemetry-path-${name}`}
              d={path}
              fill="none"
              stroke="var(--fu-accent)"
              vectorEffect="non-scaling-stroke"
            />
            {[...markers, end].map((marker, index) => (
              <line
                data-testid="telemetry-marker"
                key={`${marker}-${index}`}
                x1={xForTime(marker)}
                x2={xForTime(marker)}
                y1="0"
                y2="80"
                stroke="var(--fu-text-muted)"
                strokeDasharray="3 3"
              />
            ))}
            {visibleCursor !== null && (
              <line
                data-testid="telemetry-cursor"
                x1={xForTime(telemetry.time_s[visibleCursor])}
                x2={xForTime(telemetry.time_s[visibleCursor])}
                y1="0"
                y2="80"
                stroke="var(--fu-warning)"
              />
            )}
          </svg>
        </div>
      ))}
      {visibleCursor !== null && (
        <div data-testid="telemetry-readout">
          t = {formatValue(telemetry.time_s[visibleCursor])} s
          {visibleSelection.map((name) => (
            <span key={name}>
              {' '}{name} = {formatValue(telemetry.channels[name].values[visibleCursor])}{' '}
              {telemetry.channels[name].unit}
            </span>
          ))}
        </div>
      )}
    </div>
  );
}
