// Gate 5: load a ready-made vehicle, experiment with it, import and export
// (Work 337). Protected acceptance file added by the project owner for plan
// Phase 8. See auto-loop-workbench/GOAL.md, "Vehicle models".
import { expect, test, type Page } from '@playwright/test';

const id = (page: Page, testId: string) => page.getByTestId(testId);

test('the demo vehicle loads in 3D and runs an experiment with less downforce', async ({ page }) => {
  const errors: string[] = [];
  page.on('pageerror', (e) => errors.push(String(e)));
  await page.goto('/');
  await expect(id(page, 'status-bar')).toBeVisible();

  const demo = await (await page.request.get('/api/vehicles/demo_vehicle')).json();

  await id(page, 'workspace-setup').click();
  const select = id(page, 'vehicle-select');
  await expect(select.locator('option[value="demo_vehicle"]')).toHaveCount(1);
  await select.selectOption('demo_vehicle');
  await expect(id(page, 'vehicle-name')).toContainText('Demo');
  const view = id(page, 'viewport').getByTestId('vehicle-3d');
  await expect(view).toBeVisible();
  const box = await view.boundingBox();
  expect(box!.width).toBeGreaterThan(200);
  expect(box!.height).toBeGreaterThan(150);

  await id(page, 'workspace-simulate').click();
  await expect(id(page, 'study-select')).toHaveValue('aero_lap_race');
  const downforce = id(page, 'param-downforce_area_m2');
  await expect(downforce).toHaveValue(String(demo.parameters.downforce_area_m2));
  await expect(id(page, 'unit-fuel_load_l')).toContainText('L');

  const before = await id(page, 'run-item').count();
  await downforce.fill('0');
  await id(page, 'run-button').click();
  await expect(id(page, 'run-item')).toHaveCount(before + 1);
  await expect(id(page, 'run-status')).toContainText(/completed/i, { timeout: 150_000 });
  await expect(id(page, 'claim-badge')).toContainText('Level-0');
  await expect(id(page, 'track-map').locator('path').first()).toBeVisible();

  const runs = (await (await page.request.get('/api/runs')).json()).filter(
    (r: { study_id: string }) => r.study_id === 'aero_lap_race',
  );
  expect(runs.length).toBeGreaterThan(0);
  const latest = await (await page.request.get(`/api/runs/${runs[runs.length - 1].run_id}`)).json();
  expect(latest.vehicle_id).toBe('demo_vehicle');
  expect(latest.parameters.downforce_area_m2).toBe(0);
  expect(errors).toEqual([]);
});

test('a user imports a vehicle file, adds a 3D model and exports it', async ({ page }) => {
  const errors: string[] = [];
  page.on('pageerror', (e) => errors.push(String(e)));
  await page.goto('/');
  await expect(id(page, 'status-bar')).toBeVisible();

  const demo = await (await page.request.get('/api/vehicles/demo_vehicle')).json();
  const glb = await (await page.request.get('/api/vehicles/demo_vehicle/model')).body();
  const file = {
    format: 'formula-ultimate-vehicle',
    format_version: 1,
    name: 'Acceptance import car',
    description: 'Synthetic vehicle imported by the acceptance test',
    study_id: 'aero_lap_race',
    parameters: { ...demo.parameters, fuel_load_l: 42 },
  };

  await id(page, 'workspace-setup').click();
  await id(page, 'vehicle-import-file').setInputFiles({
    name: 'acceptance-car.json',
    mimeType: 'application/json',
    buffer: Buffer.from(JSON.stringify(file)),
  });
  await expect(id(page, 'vehicle-name')).toContainText('Acceptance import car');

  await id(page, 'vehicle-model-file').setInputFiles({
    name: 'acceptance-car.glb',
    mimeType: 'model/gltf-binary',
    buffer: glb,
  });
  await expect
    .poll(async () => {
      const list = await (await page.request.get('/api/vehicles')).json();
      const mine = list.find((v: { name: string }) => v.name === 'Acceptance import car');
      return mine ? mine.has_model : null;
    })
    .toBe(true);
  await expect(id(page, 'viewport').getByTestId('vehicle-3d')).toBeVisible();

  const downloadPromise = page.waitForEvent('download');
  await id(page, 'vehicle-export').click();
  const download = await downloadPromise;
  expect(download.suggestedFilename()).toMatch(/\.json$/);
  const path = await download.path();
  const fs = await import('node:fs');
  const exported = JSON.parse(fs.readFileSync(path!, 'utf-8'));
  expect(exported.format).toBe('formula-ultimate-vehicle');
  expect(exported.name).toBe('Acceptance import car');
  expect(exported.parameters.fuel_load_l).toBe(42);

  await id(page, 'workspace-simulate').click();
  await expect(id(page, 'param-fuel_load_l')).toHaveValue('42');
  expect(errors).toEqual([]);
});
