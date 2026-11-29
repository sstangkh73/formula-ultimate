// Records the Formula Ultimate Workbench demo video (not an acceptance test).
// Run from ui/: npx playwright test --config ../scripts/demo_video/demo.config.ts (see README.md)
import { defineConfig } from '@playwright/test';

const port = 8791;

export default defineConfig({
  testDir: '.',
  testMatch: 'demo.spec.ts',
  timeout: 900_000,
  expect: { timeout: 180_000 },
  workers: 1,
  retries: 0,
  reporter: [['list']],
  outputDir: '../../artifacts/demo-video/out',
  use: {
    baseURL: `http://127.0.0.1:${port}`,
    channel: 'msedge',
    headless: true,
    viewport: { width: 1440, height: 900 },
    video: { mode: 'on', size: { width: 1440, height: 900 } },
    launchOptions: { slowMo: 120 },
  },
  webServer: {
    command: `python -m formula_ultimate.workbench --host 127.0.0.1 --port ${port} --data-dir artifacts/demo-video/data --static-dir artifacts/demo-video/dist`,
    cwd: '../..',
    url: `http://127.0.0.1:${port}/api/health`,
    reuseExistingServer: false,
    timeout: 120_000,
    env: { PYTHONPATH: process.env.DEMO_SRC ?? 'src', FU_ASSISTANT_PROVIDER: 'fake' },
  },
});
