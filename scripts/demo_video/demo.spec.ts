// Demo video for the STEM2Connect AI Hackathon entry (not an acceptance test).
// DEMO_MODE=backup (about 3 min, features that exist now) or full (about
// 5.5 min, adds concept, technique and the vehicle platform chapter).
// Each scene shows the voice-over line as a caption and lasts at least as long
// as the line takes to speak. Long idle waits are marked as cuts for editing.
import { expect, test, type Locator, type Page } from '@playwright/test';
import * as fs from 'node:fs';
import * as path from 'node:path';

const MODE = process.env.DEMO_MODE === 'full' ? 'full' : 'backup';
const id = (page: Page, testId: string) => page.getByTestId(testId);
const WORDS_PER_SECOND = 2.5;
const scenes: { name: string; text: string; start_s: number; end_s: number }[] = [];
const cuts: { start_s: number; end_s: number }[] = [];
let t0 = 0;
const now = () => (Date.now() - t0) / 1000;

async function overlay(page: Page) {
  await page.addStyleTag({
    content: `
#demo-caption{position:fixed;left:50%;bottom:64px;transform:translateX(-50%);max-width:1120px;
 padding:14px 26px;border-radius:12px;background:rgba(8,12,20,.88);color:#fff;
 font:600 23px/1.35 "Segoe UI",system-ui,sans-serif;text-align:center;z-index:99999;
 box-shadow:0 8px 32px rgba(0,0,0,.5);border:1px solid rgba(120,180,255,.35)}
#demo-caption:empty{display:none}
#demo-tag{position:fixed;top:14px;right:18px;z-index:99999;padding:6px 14px;border-radius:999px;
 background:linear-gradient(90deg,#2b7cff,#7a3cff);color:#fff;font:700 15px "Segoe UI",sans-serif;letter-spacing:.04em}
#demo-ring{position:fixed;z-index:99998;pointer-events:none;border:3px solid #ffcc33;border-radius:8px;
 box-shadow:0 0 0 4px rgba(255,204,51,.25),0 0 24px rgba(255,204,51,.6);transition:all .35s ease}
#demo-card{position:fixed;inset:0;z-index:100000;display:flex;flex-direction:column;align-items:center;
 justify-content:center;background:radial-gradient(circle at 30% 20%,#1d3a7a,#070b16 70%);color:#fff;
 font-family:"Segoe UI",system-ui,sans-serif;text-align:center;padding:0 120px}
#demo-card .kicker{font-size:20px;letter-spacing:.25em;text-transform:uppercase;color:#7fb0ff;margin-bottom:10px}
#demo-card h1{font-size:58px;margin:0 0 18px}
#demo-card p{font-size:26px;margin:6px;color:#bcd3ff}
#demo-card ul{list-style:none;padding:0;margin:18px 0 0;text-align:left;max-width:1000px}
#demo-card li{font-size:25px;margin:12px 0;padding-left:34px;position:relative;color:#e6efff}
#demo-card li::before{content:"";position:absolute;left:0;top:11px;width:14px;height:14px;border-radius:4px;background:#2b7cff}
#demo-card code{font-family:Consolas,monospace;color:#ffd77a}
#demo-card .pills{margin-top:28px;display:flex;gap:14px;flex-wrap:wrap;justify-content:center}
#demo-card .pills span{padding:10px 20px;border-radius:999px;border:1px solid #6fa0ff;font-size:22px;color:#e6efff}
`,
  });
}

async function setText(page: Page, elementId: string, value: string) {
  await page.evaluate(({ elementId, value }) => {
    let el = document.getElementById(elementId);
    if (!el) { el = document.createElement('div'); el.id = elementId; document.body.appendChild(el); }
    el.textContent = value;
  }, { elementId, value });
}
const caption = (page: Page, text: string) => setText(page, 'demo-caption', text);
const tag = (page: Page, text: string) => setText(page, 'demo-tag', text);

async function ring(page: Page, target: Locator | null) {
  const box = target ? await target.boundingBox().catch(() => null) : null;
  await page.evaluate((b) => {
    let el = document.getElementById('demo-ring');
    if (!b) { el?.remove(); return; }
    if (!el) { el = document.createElement('div'); el.id = 'demo-ring'; document.body.appendChild(el); }
    Object.assign(el.style, { left: `${b.x - 6}px`, top: `${b.y - 6}px`, width: `${b.width + 12}px`, height: `${b.height + 12}px` });
  }, box);
}

interface Card { kicker?: string; title: string; lines?: string[]; bullets?: string[]; pills?: string[] }
async function card(page: Page, c: Card) {
  await ring(page, null);
  await page.evaluate((c) => {
    document.getElementById('demo-card')?.remove();
    const el = document.createElement('div');
    el.id = 'demo-card';
    const add = (tagName: string, text: string, parent: HTMLElement, cls?: string) => {
      const node = document.createElement(tagName);
      if (cls) node.className = cls;
      // `code` spans are marked with backticks
      text.split(/(`[^`]+`)/).forEach((part) => {
        if (part.startsWith('`')) { const code = document.createElement('code'); code.textContent = part.slice(1, -1); node.appendChild(code); }
        else node.appendChild(document.createTextNode(part));
      });
      parent.appendChild(node);
      return node;
    };
    if (c.kicker) add('div', c.kicker, el, 'kicker');
    add('h1', c.title, el);
    (c.lines ?? []).forEach((line) => add('p', line, el));
    if (c.bullets) { const ul = document.createElement('ul'); el.appendChild(ul); c.bullets.forEach((b) => add('li', b, ul)); }
    if (c.pills) { const row = document.createElement('div'); row.className = 'pills'; el.appendChild(row); c.pills.forEach((p) => add('span', p, row)); }
    document.body.appendChild(el);
  }, c);
}
async function uncard(page: Page) {
  await page.evaluate(() => document.getElementById('demo-card')?.remove());
}

/** Run one scene: caption, actions, then hold until the narration fits. */
async function scene(page: Page, name: string, text: string, actions: () => Promise<void> = async () => {}) {
  const start = now();
  await caption(page, text);
  await actions();
  const speak = text.split(/\s+/).length / WORDS_PER_SECOND + 1.0;
  const removed = cuts.filter((c) => c.start_s >= start).reduce((sum, c) => sum + (c.end_s - c.start_s), 0);
  const elapsed = now() - start - removed;
  if (elapsed < speak) await page.waitForTimeout((speak - elapsed) * 1000);
  scenes.push({ name, text, start_s: start, end_s: now() });
}

/** Await something slow; if it takes more than 6 s, mark the idle middle as a cut. */
async function slow(work: () => Promise<unknown>) {
  const start = now();
  await work();
  const end = now();
  if (end - start > 6) cuts.push({ start_s: start + 2.5, end_s: end - 0.8 });
}

async function runAndWait(page: Page) {
  const before = await id(page, 'run-item').count();
  await ring(page, id(page, 'run-button'));
  await id(page, 'run-button').click();
  await slow(async () => {
    await expect(id(page, 'run-item')).toHaveCount(before + 1);
    await expect(id(page, 'run-status')).toContainText(/completed/i);
  });
}

async function setParam(page: Page, name: string, value: string) {
  const input = id(page, `param-${name}`);
  await ring(page, input);
  await input.fill(value);
  await input.blur();
  await page.waitForTimeout(400);
}

test('demo', async ({ page }) => {
  t0 = Date.now(); // the video starts with the page, so these are video times
  const full = MODE === 'full';
  const hasVehicles = full && (await page.request.get('/api/vehicles')).status() === 200;
  await page.goto('/');
  await expect(id(page, 'status-bar')).toBeVisible();
  await overlay(page);

  // ---- opening -------------------------------------------------------------
  await card(page, { kicker: 'STEM2Connect AI Hackathon', title: 'Formula Ultimate Workbench',
    lines: ['An open-source, professional vehicle simulation platform'],
    pills: ['Open source (MIT)', 'Physics engine', 'CAD-style UI', 'Built-in AI agent'] });
  await scene(page, 'title', 'Meet Formula Ultimate Workbench: an open-source, professional vehicle simulation platform, with an AI agent built right in.');

  if (full) {
    await card(page, { kicker: 'The idea', title: 'Test a car idea in seconds, not months',
      bullets: ['Load a ready-made car, or bring your own', 'Change one thing: downforce, fuel, power, mass', 'Physics shows the consequence, with every number traceable', 'An AI co-pilot runs the experiments for you'] });
    await scene(page, 'concept', 'Here is the idea. Testing a vehicle idea for real is slow and expensive. So we built a platform where anyone can load a car, change one thing, like downforce or fuel, and see the physical consequence in seconds. And an AI co-pilot can run those experiments for you.');
    await card(page, { kicker: 'Under the hood', title: 'How it is built',
      bullets: ['Python physics models, served by a local `FastAPI` server', 'React + `three.js` front end in a CAD-style layout', 'Every run stored with seed, model version and a `SHA-256` hash', 'AI tools generated from the same functions as the API'] });
    await scene(page, 'architecture', 'Under the hood, the physics runs in Python models behind a local FastAPI server. The front end is React and three.js. Every run is stored with its seed, model version and a SHA-256 hash, so any result can be replayed exactly. And the AI uses tools generated from the very same functions as the API.');
  }
  await uncard(page);

  // ---- CAD shell -------------------------------------------------------------
  await tag(page, 'CAD-style workbench');
  await scene(page, 'shell', 'It feels like the CAD tools engineers already know: workspaces across the top, a ribbon of commands, a model browser, a viewport, a property panel and a timeline.', async () => {
    for (const ws of ['setup', 'circuit', 'simulate', 'results', 'ai-tune', 'simulate']) {
      await ring(page, id(page, `workspace-${ws}`));
      await id(page, `workspace-${ws}`).click();
      await page.waitForTimeout(450);
    }
    for (const part of ['ribbon', 'browser-tree', 'property-panel', 'timeline']) {
      await ring(page, id(page, part));
      await page.waitForTimeout(550);
    }
  });

  // ---- use case: full race ---------------------------------------------------
  await tag(page, 'Use case: energy and heat over a full race');
  await scene(page, 'params', 'Pick a study. Every parameter carries SI units and safe bounds, so an impossible value is caught before anything runs.', async () => {
    await id(page, 'study-select').selectOption('full_race');
    await page.waitForTimeout(400);
    await setParam(page, 'commanded_tractive_force_n', '99999');
    await ring(page, id(page, 'param-error-commanded_tractive_force_n'));
    await page.waitForTimeout(1200);
    await setParam(page, 'commanded_tractive_force_n', '5200');
  });
  await scene(page, 'run', 'Press run, or just hit R. The model integrates forces, energy and heat step by step until the race ends.', async () => {
    await runAndWait(page);
    await ring(page, id(page, 'claim-badge'));
  });
  await scene(page, 'telemetry', 'Read the telemetry, check the conservation residuals, and open the replay record with its seed and hash. Nothing is hidden.', async () => {
    for (const tab of ['tab-telemetry', 'tab-residuals', 'tab-replay', 'tab-telemetry']) {
      await ring(page, id(page, tab));
      await id(page, tab).click();
      await page.waitForTimeout(900);
    }
    await ring(page, id(page, 'bottom-panel'));
  });
  if (full) {
    await scene(page, 'residuals', 'That residual tab matters. Energy in must equal energy out. If the books do not balance, the workbench shows it, instead of quietly correcting it.', async () => {
      await id(page, 'tab-residuals').click();
      await ring(page, id(page, 'residuals-table'));
    });
  }

  // ---- vehicle platform (full only, once Phase 8 exists) ----------------------
  if (hasVehicles) {
    await card(page, { kicker: 'New physics model', title: 'Downforce and fuel, explained',
      bullets: ['Corner speed: grip = friction × (weight + downforce)', 'Straights: power and traction limit acceleration, drag fights back', 'Braking pass backwards, so every corner is reached at a safe speed', 'Fuel in litres → energy → mass: the car gets lighter every lap', 'Energy residual checked on every lap'] });
    await scene(page, 'aero-physics', 'For the vehicle platform we added a new lap model. In a corner, grip is friction times weight plus downforce, so more downforce means faster corners. On the straights, engine power and traction push, while drag fights back. A backward braking pass makes sure every corner is reached at a safe speed. Fuel is entered in litres, turned into energy and mass, so the car gets lighter every lap.');
    await uncard(page);
    await tag(page, 'Use case: bring your own car');
    await scene(page, 'vehicle', 'Now the platform part. Open the setup workspace, choose the demo car, and it appears in 3D. Your own car is just a vehicle file plus an optional glTF model.', async () => {
      await id(page, 'workspace-setup').click();
      await ring(page, id(page, 'vehicle-select'));
      await id(page, 'vehicle-select').selectOption('demo_vehicle');
      await page.waitForTimeout(900);
      await ring(page, id(page, 'vehicle-3d'));
      await page.waitForTimeout(1800);
    });
    await scene(page, 'baseline', 'Run the demo car as it comes. This is our baseline.', async () => {
      await id(page, 'workspace-simulate').click();
      await runAndWait(page);
    });
    await scene(page, 'downforce', 'Experiment one: cut the downforce to zero. Corner speeds drop, the straights get a little faster, and the lap time tells you which effect wins.', async () => {
      await setParam(page, 'downforce_area_m2', '0');
      await runAndWait(page);
      await ring(page, id(page, 'run-history'));
    });
    await scene(page, 'fuel-heavy', 'Experiment two: fill it up. More fuel means more mass, so the first laps get slower.', async () => {
      const demo = await (await page.request.get('/api/vehicles/demo_vehicle')).json();
      await setParam(page, 'downforce_area_m2', String(demo.parameters.downforce_area_m2));
      await setParam(page, 'fuel_load_l', '180');
      await runAndWait(page);
    });
    await scene(page, 'fuel-out', 'Experiment three: too little fuel. The race stops where the tank runs dry, and the result says fuel exhausted. A failure is a result, never hidden.', async () => {
      await setParam(page, 'fuel_load_l', '5');
      await runAndWait(page);
      await ring(page, id(page, 'run-history'));
    });
  }

  // ---- use case: digital race ------------------------------------------------
  await tag(page, 'Use case: strategy, wear and reliability');
  await scene(page, 'digital', 'A different use case: a multi-lap strategy race with tyre wear, damage and random reliability failures. Push the pace and the risk goes up. The same seed always gives the same answer.', async () => {
    await id(page, 'study-select').selectOption('digital_race');
    await page.waitForTimeout(500);
    await setParam(page, 'pace_factor', '1.2');
    await runAndWait(page);
    await id(page, 'tab-telemetry').click();
    await ring(page, id(page, 'bottom-panel'));
  });

  // ---- setups and diff ---------------------------------------------------------
  await tag(page, 'Setups');
  await scene(page, 'setups', 'Save setups by name, and compare them parameter by parameter. The diff shows exactly what changed.', async () => {
    await id(page, 'study-select').selectOption('full_race');
    await id(page, 'workspace-setup').click();
    await page.waitForTimeout(500);
    await ring(page, id(page, 'setup-name'));
    await id(page, 'setup-name').fill('Baseline');
    await id(page, 'setup-save').click();
    await expect(id(page, 'setup-item')).toHaveCount(1);
    await setParam(page, 'commanded_tractive_force_n', '6500');
    await setParam(page, 'active_cooling_command', '0.9');
    await id(page, 'setup-name').fill('Aggressive');
    await id(page, 'setup-save').click();
    await expect(id(page, 'setup-item')).toHaveCount(2);
    await id(page, 'setup-diff-a').selectOption({ label: 'Baseline' });
    await id(page, 'setup-diff-b').selectOption({ label: 'Aggressive' });
    await ring(page, id(page, 'setup-diff'));
    await page.waitForTimeout(1500);
  });

  // ---- compare runs --------------------------------------------------------------
  await tag(page, 'Compare');
  await scene(page, 'compare', 'Then compare runs side by side: metric deltas from the first run, and telemetry from both runs overlaid on one chart.', async () => {
    await id(page, 'workspace-simulate').click();
    await runAndWait(page);
    const runs = (await (await page.request.get('/api/runs')).json()).filter((r: { study_id: string }) => r.study_id === 'full_race');
    await id(page, 'workspace-results').click();
    for (const run of runs.slice(-2)) {
      const box = id(page, `compare-select-${run.run_id}`);
      await ring(page, box);
      await box.check();
    }
    await ring(page, id(page, 'compare-run'));
    await id(page, 'compare-run').click();
    await expect(id(page, 'compare-overlay')).toBeVisible();
    await ring(page, id(page, 'compare-panel'));
    await page.waitForTimeout(1500);
  });

  // ---- closed-loop lap and 3D --------------------------------------------------------
  await tag(page, 'Use case: closed-loop driving');
  await scene(page, 'lap', 'Another use case: a closed-loop lap, where a steering controller drives a car around a synthetic track. The path is coloured by speed.', async () => {
    await id(page, 'workspace-simulate').click();
    await id(page, 'study-select').selectOption('corridor_lap');
    await runAndWait(page);
    await id(page, 'workspace-circuit').click();
    await ring(page, id(page, 'track-map'));
    await page.waitForTimeout(1200);
  });
  await scene(page, '3d', 'Switch the viewport to 3D, use the view cube, and press play on the timeline to replay the car around the lap.', async () => {
    await ring(page, id(page, 'view-mode-3d'));
    await id(page, 'view-mode-3d').click();
    await expect(id(page, 'track-view-3d')).toBeVisible();
    await page.waitForTimeout(800);
    await ring(page, id(page, 'view-cube'));
    await page.getByRole('button', { name: 'View TOP' }).click();
    await page.waitForTimeout(900);
    await page.getByRole('button', { name: 'View FRONT' }).click();
    await ring(page, id(page, 'timeline'));
    await page.getByRole('button', { name: 'Play' }).click();
    await page.waitForTimeout(3500);
    await ring(page, id(page, 'viewport'));
  });

  // ---- design exploration ----------------------------------------------------------
  await tag(page, 'Design exploration');
  await scene(page, 'sweep', 'Explore a whole design space at once. A two-dimensional sweep runs every combination and draws a heatmap of the result.', async () => {
    await id(page, 'workspace-simulate').click();
    await id(page, 'study-select').selectOption('full_race');
    await page.waitForTimeout(500);
    await ring(page, id(page, 'sweep-panel'));
    await id(page, 'sweep-dimensions').selectOption('2');
    await id(page, 'sweep-axis-0-steps').fill('5');
    await id(page, 'sweep-axis-1-steps').fill('5');
    await ring(page, id(page, 'sweep-start'));
    await id(page, 'sweep-start').click();
    await slow(() => expect(id(page, 'sweep-heatmap')).toBeVisible());
    await id(page, 'sweep-heatmap').scrollIntoViewIfNeeded();
    await ring(page, id(page, 'sweep-heatmap'));
    await page.waitForTimeout(1200);
  });
  await scene(page, 'optimizer', 'Or let the seeded optimizer search for the best setup inside your limits, starting from your baseline.', async () => {
    await id(page, 'workspace-ai-tune').click();
    await ring(page, id(page, 'optimizer-start'));
    await id(page, 'optimizer-start').click();
    await slow(() => expect(id(page, 'optimizer-best')).toContainText(/\d/));
    await ring(page, id(page, 'optimizer-panel'));
  });

  // ---- AI -------------------------------------------------------------------------
  if (full) {
    await card(page, { kicker: 'Built-in AI agent', title: 'The AI works the workbench for you',
      bullets: ['Every internal capability is a tool: runs, setups, sweeps, optimizer, compare', 'A bounded agent loop: at most 12 tool calls and 50 runs per request', 'Connect Anthropic, OpenAI, Gemini, or an OpenAI-compatible endpoint', 'Keys are stored locally and sent to the provider you choose', 'This video uses the built-in rule-based test provider, not a live model'] });
    await scene(page, 'ai-concept', 'Now the AI. The assistant uses workbench tools to start runs, save setups, sweep, optimize and compare, with limits on every request. It supports several AI providers. This recording uses our built-in rule-based test provider, not a live language model. The runs are real.');
    await uncard(page);
  }
  await tag(page, 'AI agent: rule-based test provider, not a live model');
  await scene(page, 'ai-ask', 'Just ask in plain language.', async () => {
    await id(page, 'assistant-provider-select').selectOption('fake');
    await ring(page, id(page, 'assistant-chat-input'));
    await id(page, 'assistant-chat-input').click();
    await id(page, 'assistant-chat-input').pressSequentially('Run full_race with the default setup and tell me the race time.', { delay: 30 });
    await ring(page, id(page, 'assistant-chat-send'));
    await id(page, 'assistant-chat-send').click();
  });
  await scene(page, 'ai-tools', 'The AI operates the workbench for you. It calls the same internal tools, starts a real run, waits for it, and shows every step it took.', async () => {
    await slow(() => expect(id(page, 'assistant-chat-reply').last()).toContainText(/\d/));
    await ring(page, id(page, 'tool-call-card').first());
    await page.waitForTimeout(1200);
    await ring(page, id(page, 'assistant-chat-reply').last());
  });
  await scene(page, 'ai-explain', 'It can also explain a run and suggest a change. Suggestions are checked against the parameter bounds, marked untested, and become a real run with one click.', async () => {
    await ring(page, id(page, 'assistant-explain'));
    await id(page, 'assistant-explain').click();
    await expect(id(page, 'assistant-suggestion').first()).toBeVisible();
    await id(page, 'assistant-suggestion').first().scrollIntoViewIfNeeded();
    await ring(page, id(page, 'assistant-suggestion').first());
    await page.waitForTimeout(1500);
    const before = await id(page, 'run-item').count();
    await ring(page, id(page, 'assistant-apply-0'));
    await id(page, 'assistant-apply-0').click();
    await slow(() => expect(id(page, 'run-item')).toHaveCount(before + 1));
  });
  await scene(page, 'ai-history', 'Everything the AI starts lands in your run history, ready to compare. Plug in Anthropic, OpenAI, Gemini, or your own endpoint, right inside the app.', async () => {
    await ring(page, id(page, 'assistant-provider-select'));
    await page.waitForTimeout(1500);
    await id(page, 'workspace-simulate').click();
    await ring(page, id(page, 'run-history'));
  });

  // ---- honesty and closing -------------------------------------------------------------
  if (full) {
    await card(page, { kicker: 'Honest by design', title: 'What Level-0 means',
      bullets: ['Reduced-order or synthetic models: fast, transparent, comparable', 'Good for comparing ideas under the same assumptions', 'Not a lap-time prediction, not a validated real car', 'The label is on every result, so nobody is misled'] });
    await scene(page, 'level0', 'One more thing: honesty. Every result is labelled Level-0. These are reduced-order, synthetic models. They are fast and transparent, and great for comparing ideas under the same assumptions. They are not a lap-time prediction for a real car, and the workbench never pretends they are.');
    await card(page, { kicker: 'Try it', title: 'One click to start',
      bullets: ['Double-click the desktop icon: it opens as its own app window', 'Simulation runs locally on 127.0.0.1', 'Bilingual user guide, English and Thai', 'Open source under the MIT licence'] });
    await scene(page, 'try', 'Getting started takes one double-click. The workbench opens as its own desktop window, runs the simulation locally, ships with a bilingual user guide, and it is open source under the MIT licence.');
  } else {
    await tag(page, 'Honest by design');
    await scene(page, 'honesty', 'And every result is labelled Level-0, so you always know what the model can and cannot claim.', async () => {
      await ring(page, id(page, 'claim-badge'));
    });
  }

  await ring(page, null);
  await card(page, { kicker: 'STEM2Connect AI Hackathon', title: 'Formula Ultimate Workbench',
    lines: ['Open source. Physics first. AI on your side.'],
    pills: ['MIT licence', 'Level-0 physics', 'AI agent tools', 'CAD-style UI'] });
  await caption(page, '');
  await scene(page, 'end', 'Formula Ultimate Workbench. Open source. Physics first. AI on your side.');
  await page.waitForTimeout(1500);

  const out = path.join(__dirname, '..', '..', 'artifacts', 'demo-video', 'out');
  fs.mkdirSync(out, { recursive: true });
  fs.writeFileSync(path.join(out, 'scenes.json'), JSON.stringify({ mode: MODE, hasVehicles, scenes, cuts }, null, 2));
});
