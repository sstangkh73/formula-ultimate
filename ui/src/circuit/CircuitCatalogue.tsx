import type { Circuit, Corridor } from '../api/types';

interface CircuitCatalogueProps {
  circuits: Circuit[];
  corridors: Corridor[];
  selectedCorridorId: string;
  onSelectCorridor: (id: string) => void;
  loading: boolean;
  error: string | null;
}

export function CircuitCatalogue({ circuits, corridors, selectedCorridorId, onSelectCorridor, loading, error }: CircuitCatalogueProps) {
  return (
    <aside data-testid="circuit-catalogue" className="fu-circuit-catalogue">
      {loading && <div>Loading catalogues…</div>}
      {error && <div role="alert">{error}</div>}
      <h2>Corridors (synthetic)</h2>
      {corridors.map((corridor) => (
        <button
          type="button"
          key={corridor.corridor_id}
          data-testid={`corridor-option-${corridor.corridor_id}`}
          aria-pressed={selectedCorridorId === corridor.corridor_id}
          onClick={() => onSelectCorridor(corridor.corridor_id)}
        >
          <span>{corridor.corridor_id}</span>
          <span className="fu-catalogue-number">{corridor.length_m?.toFixed?.(1) ?? '—'} m</span>
          <span>{corridor.closed_loop ? 'closed' : 'open'}</span>
        </button>
      ))}
      <h2>Circuit catalogue</h2>
      <p className="fu-circuit-note">No centreline geometry: lap simulation runs on synthetic corridors only.</p>
      {circuits.map((circuit) => (
        <article data-testid="circuit-card" key={circuit.circuit_id}>
          <h3>{circuit.name}</h3>
          <div>{circuit.country ?? '—'}</div>
          <div className="fu-catalogue-number">{circuit.lap_length_m.toFixed(0)} m · {circuit.race_laps} laps</div>
          {circuit.turns !== undefined && <div>{String(circuit.turns)} turns</div>}
          {!circuit.has_centreline && <span className="fu-circuit-tag">no centreline</span>}
        </article>
      ))}
    </aside>
  );
}
