import type { Vehicle } from '../api/types';

export function VehiclePanel(props: { vehicles: Vehicle[]; selectedId: string; loading: boolean; error: string | null; busy: boolean; onSelect(id: string): void; onImport(file: File): void; onUploadModel(file: File): void; onExport(): void }) {
  const { vehicles, selectedId, loading, error, busy, onSelect, onImport, onUploadModel, onExport } = props;
  const selected = vehicles.find((vehicle) => vehicle.vehicle_id === selectedId);
  return <section className="fu-vehicle-panel">
    <h2>Vehicle</h2>
    <label htmlFor="vehicle-select">Vehicle</label>
    <select id="vehicle-select" data-testid="vehicle-select" value={selectedId} onChange={(event) => onSelect(event.target.value)} disabled={loading || busy}>
      <option value="">No vehicle</option>
      {vehicles.map((vehicle) => <option key={vehicle.vehicle_id} value={vehicle.vehicle_id}>{vehicle.name}</option>)}
    </select>
    <div data-testid="vehicle-name">{selected ? selected.name : 'No vehicle selected'}</div>
    {selected ? <div className="fu-vehicle-meta"><p>{selected.description}</p><p>{selected.claim_level ?? 'Level-0'} · {selected.builtin ? 'built in' : 'imported'}</p></div> : null}
    <label htmlFor="vehicle-import-file">Import vehicle (.json)</label>
    <input id="vehicle-import-file" type="file" accept=".json,application/json" data-testid="vehicle-import-file" disabled={busy} onChange={(event) => { const file = event.target.files?.[0]; event.target.value = ''; if (file) onImport(file); }} />
    <label htmlFor="vehicle-model-file">3D model (.glb)</label>
    <input id="vehicle-model-file" type="file" accept=".glb,model/gltf-binary" data-testid="vehicle-model-file" disabled={!selected || selected.builtin || busy} onChange={(event) => { const file = event.target.files?.[0]; event.target.value = ''; if (file) onUploadModel(file); }} />
    {selected?.builtin ? <small>Built-in models cannot be replaced.</small> : null}
    <button type="button" data-testid="vehicle-export" disabled={!selected || busy} onClick={onExport}>Export .json</button>
    {error ? <div role="alert">{error}</div> : null}
  </section>;
}
