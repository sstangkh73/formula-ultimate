import { useEffect, useState } from 'react';
import { api, type createApiClient } from './api/client';
import type { Study } from './api/types';
import { Shell } from './shell/Shell';
import type { RendererFactory } from './viewport3d/TrackView3D';

type Client = Pick<ReturnType<typeof createApiClient>, 'listStudies'> &
  Partial<Pick<ReturnType<typeof createApiClient>, 'createRun' | 'getRun' | 'getTelemetry' | 'listCircuits' | 'listCorridors' | 'createSetup' | 'listSetups' | 'listVehicles' | 'getVehicle' | 'createVehicle' | 'exportVehicle' | 'uploadVehicleModel' | 'getVehicleModel' | 'compareRuns' | 'createSweep' | 'getSweep' | 'createOptimization' | 'getOptimization' | 'explainRun' | 'listProviders' | 'saveProvider' | 'deleteProvider' | 'chat'>>;

export function App({ client = api, pollIntervalMs, createRenderer3D }: { client?: Client; pollIntervalMs?: number; createRenderer3D?: RendererFactory }) {
  const [studies, setStudies] = useState<Study[]>([]);
  const [studyId, setStudyId] = useState('');
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    client
      .listStudies()
      .then((loaded) => {
        setStudies(loaded);
        setStudyId((current) => current || (loaded[0]?.study_id ?? ''));
      })
      .catch((reason: unknown) => setError(reason instanceof Error ? reason.message : String(reason)));
  }, [client]);

  return <Shell studies={studies} selectedStudyId={studyId} onStudyChange={setStudyId} error={error} runClient={client} catalogueClient={client} setupClient={client} vehicleClient={client} compareClient={client} sweepClient={client} tuneClient={client} pollIntervalMs={pollIntervalMs} createRenderer3D={createRenderer3D} />;
}
