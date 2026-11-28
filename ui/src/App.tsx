import { useEffect, useState } from 'react';
import { api, type createApiClient } from './api/client';
import type { Study } from './api/types';
import { Shell } from './shell/Shell';

type Client = Pick<ReturnType<typeof createApiClient>, 'listStudies'> &
  Partial<Pick<ReturnType<typeof createApiClient>, 'createRun' | 'getRun' | 'getTelemetry' | 'listCircuits' | 'listCorridors'>>;

export function App({ client = api, pollIntervalMs }: { client?: Client; pollIntervalMs?: number }) {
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

  return <Shell studies={studies} selectedStudyId={studyId} onStudyChange={setStudyId} error={error} runClient={client} catalogueClient={client} pollIntervalMs={pollIntervalMs} />;
}
