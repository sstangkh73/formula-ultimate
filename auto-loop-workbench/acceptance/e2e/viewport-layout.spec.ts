// Gate 5: viewport layout (Work 336, problem report 336).
// Protected acceptance file. The 22 px corner mark must stay small and must
// not cover the viewport drawing in any workspace.
import { expect, test } from '@playwright/test';

const workspaces = ['setup', 'circuit', 'simulate', 'results', 'ai-tune'];

test('viewport corner mark stays small in every workspace', async ({ page }) => {
  await page.goto('/');
  await expect(page.getByTestId('status-bar')).toBeVisible();

  for (const workspace of workspaces) {
    await page.getByTestId(`workspace-${workspace}`).click();
    const viewport = page.getByTestId('viewport');
    await expect(viewport, workspace).toBeVisible();
    const area = await viewport.boundingBox();
    expect(area, workspace).not.toBeNull();

    const mark = viewport.locator('.fu-viewport-mark');
    if ((await mark.count()) > 0) {
      const box = await mark.first().boundingBox();
      expect(box, workspace).not.toBeNull();
      expect(box!.width, `${workspace} mark width`).toBeLessThanOrEqual(32);
      expect(box!.height, `${workspace} mark height`).toBeLessThanOrEqual(32);
    }

    // No overlay icon inside the viewport may cover more than a quarter of it.
    const icons = viewport.locator('svg.lucide');
    for (let i = 0; i < (await icons.count()); i += 1) {
      const box = await icons.nth(i).boundingBox();
      if (box === null) continue;
      expect(box.width * box.height, `${workspace} icon ${i} area`).toBeLessThan(
        (area!.width * area!.height) / 4,
      );
    }
  }
});
