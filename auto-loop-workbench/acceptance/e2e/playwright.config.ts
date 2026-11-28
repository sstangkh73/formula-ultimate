// Gate 5 configuration (Work 300). Protected acceptance file.
// verify.ps1 copies this directory to ui/e2e-acceptance/ and runs it from ui/,
// so @playwright/test resolves from ui/node_modules.
import { defineConfig } from '@playwright/test';

const port = 8765;

export default defineConfig({
  testDir: '.',
  timeout: 180_000,
  expect: { timeout: 60_000 },
  workers: 1,
  retries: 0,
  reporter: [['list']],
  use: {
    baseURL: `http://127.0.0.1:${port}`,
    channel: 'msedge',
    headless: true,
    viewport: { width: 1280, height: 800 },
  },
  webServer: {
    command: `python -m formula_ultimate.workbench --host 127.0.0.1 --port ${port} --data-dir ../artifacts/workbench-e2e --static-dir dist`,
    cwd: '..',
    url: `http://127.0.0.1:${port}/api/health`,
    reuseExistingServer: false,
    timeout: 120_000,
    env: { PYTHONPATH: '../src', FU_ASSISTANT_PROVIDER: 'fake' },
  },
});
