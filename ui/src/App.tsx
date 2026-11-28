import { useEffect, useState } from 'react';
import { api, type createApiClient } from './api/client';
import type { Study } from './api/types';

type Client = Pick<ReturnType<typeof createApiClient>, 'listStudies'>;

export function App({ client = api }: { client?: Client }) {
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

  const study = studies.find((item) => item.study_id === studyId);

  return (
    <main>
      <header>
        <h1>Formula Ultimate Workbench</h1>
        <span data-testid="claim-badge">{study?.claim_level ?? 'Level-0'}</span>
      </header>
      {error && <div role="alert">{error}</div>}
      <label htmlFor="study-select">Study</label>
      <select
        id="study-select"
        data-testid="study-select"
        value={studyId}
        onChange={(event) => setStudyId(event.target.value)}
      >
        {studies.map((item) => (
          <option key={item.study_id} value={item.study_id}>
            {item.title}
          </option>
        ))}
      </select>
    </main>
  );
}
