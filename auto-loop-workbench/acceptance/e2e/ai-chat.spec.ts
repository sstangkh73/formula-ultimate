// Gate 5: AI chat with tool calls in the AI Tune workspace (Work 327).
// Protected acceptance file, added by the project owner for plan row 317c.
// See auto-loop-workbench/GOAL.md, "UI contract". The server runs with
// FU_ASSISTANT_PROVIDER=fake (playwright.config.ts), so no vendor API is called.
import { expect, test, type Page } from '@playwright/test';

const id = (page: Page, testId: string) => page.getByTestId(testId);

test('the AI chat runs a study through tools and shows every tool call', async ({ page }) => {
  const errors: string[] = [];
  page.on('pageerror', (e) => errors.push(String(e)));
  await page.goto('/');
  await expect(id(page, 'status-bar')).toBeVisible();

  await id(page, 'workspace-simulate').click();
  const runsBefore = await id(page, 'run-item').count();

  await id(page, 'workspace-ai-tune').click();
  const provider = id(page, 'assistant-provider-select');
  await expect(provider).toBeVisible();
  await expect(provider.locator('option[value="fake"]')).toHaveCount(1);
  await provider.selectOption('fake');

  await id(page, 'assistant-chat-input').fill('Please run full_race with the default setup and report the result.');
  await id(page, 'assistant-chat-send').click();

  await expect(id(page, 'assistant-chat-reply').last()).toContainText(/\d/, { timeout: 150_000 });
  await expect(id(page, 'tool-call-card').first()).toBeVisible();
  await expect(id(page, 'assistant-chat-provider').last()).toContainText(/fake/i);

  await id(page, 'workspace-simulate').click();
  await expect(id(page, 'run-item')).toHaveCount(runsBefore + 1);
  expect(errors).toEqual([]);
});
