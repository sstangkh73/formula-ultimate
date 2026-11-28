// Gate 5: UI contract of the Formula Ultimate Workbench (Work 300).
// Protected acceptance file. See auto-loop-workbench/GOAL.md, "UI contract".
import { expect, test, type Page } from '@playwright/test';

const id = (page: Page, testId: string) => page.getByTestId(testId);

async function open(page: Page, errors: string[]) {
  page.on('pageerror', (e) => errors.push(String(e)));
  await page.goto('/');
  await expect(id(page, 'status-bar')).toBeVisible();
}

async function chooseStudy(page: Page, studyId: string) {
  await id(page, 'workspace-simulate').click();
  await id(page, 'study-select').selectOption(studyId);
}

async function runAndWait(page: Page) {
  const before = await id(page, 'run-item').count();
  await id(page, 'run-button').click();
  await expect(id(page, 'run-item')).toHaveCount(before + 1);
  await expect(id(page, 'run-status')).toContainText(/completed/i);
}

test('CAD-style shell is complete', async ({ page }) => {
  const errors: string[] = [];
  await open(page, errors);
  for (const testId of [
    'app-menu', 'quick-access', 'workspace-switcher', 'ribbon', 'browser-tree', 'viewport',
    'view-cube', 'nav-bar', 'property-panel', 'bottom-panel', 'tab-telemetry', 'tab-residuals',
    'tab-console', 'tab-replay', 'timeline', 'status-bar',
  ]) {
    await expect(id(page, testId), testId).toBeVisible();
  }
  await expect(id(page, 'viewport').locator('canvas, svg').first()).toBeVisible();

  await id(page, 'workspace-setup').click();
  await expect(id(page, 'ribbon-group').first()).toBeVisible();
  const setupRibbon = await id(page, 'ribbon').innerText();
  await id(page, 'workspace-simulate').click();
  await expect(id(page, 'ribbon-group').first()).toBeVisible();
  expect(await id(page, 'ribbon').innerText()).not.toEqual(setupRibbon);
  for (const ws of ['workspace-circuit', 'workspace-results', 'workspace-ai-tune']) {
    await id(page, ws).click();
    await expect(id(page, 'ribbon-group').first()).toBeVisible();
  }

  const layout = await page.evaluate(() => {
    const rgb = getComputedStyle(document.body).backgroundColor.match(/[\d.]+/g)!.map(Number);
    const lin = (c: number) => { const s = c / 255; return s <= 0.04045 ? s / 12.92 : ((s + 0.055) / 1.055) ** 2.4; };
    return {
      luminance: 0.2126 * lin(rgb[0]) + 0.7152 * lin(rgb[1]) + 0.0722 * lin(rgb[2]),
      overflow: document.documentElement.scrollWidth - document.documentElement.clientWidth,
    };
  });
  expect(layout.luminance).toBeLessThan(0.2);
  expect(layout.overflow).toBeLessThanOrEqual(0);
  expect(errors).toEqual([]);
});

test('schema-driven parameters with units and validation', async ({ page }) => {
  const errors: string[] = [];
  await open(page, errors);
  await chooseStudy(page, 'full_race');
  const options = await id(page, 'study-select').locator('option').evaluateAll(
    (els) => els.map((e) => (e as HTMLOptionElement).value));
  for (const s of ['full_race', 'digital_race', 'corridor_lap']) expect(options).toContain(s);

  const name = 'commanded_tractive_force_n';
  await expect(id(page, `param-${name}`)).toBeVisible();
  await expect(id(page, `unit-${name}`)).toContainText('N');
  await expect(id(page, 'unit-initial_onboard_energy_j')).toContainText('J');

  await id(page, `param-${name}`).fill('1e30');
  await id(page, `param-${name}`).blur();
  await expect(id(page, `param-error-${name}`)).toBeVisible();
  await expect(id(page, 'run-button')).toBeDisabled();
  expect(errors).toEqual([]);
});

test('run a full race and read telemetry, residuals and replay', async ({ page }) => {
  const errors: string[] = [];
  await open(page, errors);
  await chooseStudy(page, 'full_race');
  await runAndWait(page);
  await expect(id(page, 'claim-badge')).toContainText('Level-0');
  await id(page, 'tab-telemetry').click();
  await expect(id(page, 'telemetry-chart').locator('canvas, svg').first()).toBeVisible();
  await id(page, 'tab-replay').click();
  await expect(id(page, 'bottom-panel')).toContainText(/[0-9a-f]{64}/);
  await id(page, 'tab-residuals').click();
  await expect(id(page, 'bottom-panel')).toContainText(/residual/i);

  const before = await id(page, 'run-item').count();
  await page.locator('body').click({ position: { x: 5, y: 5 } });
  await page.keyboard.press('r');
  await expect(id(page, 'run-item')).toHaveCount(before + 1);
  expect(errors).toEqual([]);
});

test('closed-loop lap draws the track map', async ({ page }) => {
  const errors: string[] = [];
  await open(page, errors);
  await chooseStudy(page, 'corridor_lap');
  await runAndWait(page);
  await id(page, 'workspace-circuit').click();
  await expect(id(page, 'track-map').locator('path').first()).toBeVisible();
  expect(errors).toEqual([]);
});

test('sweep, optimizer and assistant are reachable by clicking', async ({ page }) => {
  const errors: string[] = [];
  await open(page, errors);
  await chooseStudy(page, 'full_race');
  await runAndWait(page);

  await id(page, 'sweep-start').click();
  await expect(id(page, 'sweep-result')).toBeVisible();

  await id(page, 'workspace-ai-tune').click();
  await id(page, 'optimizer-start').click();
  await expect(id(page, 'optimizer-best')).toContainText(/\d/, { timeout: 150_000 });

  await id(page, 'assistant-explain').click();
  await expect(id(page, 'assistant-text')).not.toBeEmpty();
  await expect(id(page, 'assistant-text')).toBeVisible();
  expect(errors).toEqual([]);
});
