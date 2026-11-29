# Work 333 Plan: open the workbench as a desktop app window

Status: Completed

## Objective

Let a user open the workbench like a desktop program: double-click a desktop
icon, a standalone window opens (no address bar or tabs), and closing the
window stops the server. The user asked for option 1, the Edge app window,
over pywebview or Electron/Tauri.

## Scope

- `scripts/run_workbench.ps1` gains `-App`:
  - builds the UI only when `ui/dist/index.html` is missing or older than
    `ui/src`, `ui/index.html`, `ui/package.json` or `ui/vite.config.ts`
    (unless `-SkipBuild`);
  - finds `msedge.exe` (Program Files, Program Files (x86), PATH), exit 6 if
    missing;
  - if `/api/health` already answers on the port, reuses that server and
    leaves it running;
  - otherwise starts the server in the background with output in
    `<DataDir>/logs/server.out.log` / `server.err.log`, waits up to 60 s for
    `/api/health`, exit 7 if it exits or never answers;
  - opens `msedge --app=http://127.0.0.1:<Port>/` with a dedicated profile
    `<DataDir>/edge-app-profile`, waits until no Edge process uses that
    profile, then stops the server process tree;
  - in `-App` mode error messages are also shown in a popup, because the
    shortcut hides the console.
- New `scripts/install_workbench_shortcut.ps1`: creates
  `Formula Ultimate Workbench.lnk` on the Desktop (or `-Destination`) that
  runs `pwsh -NoProfile -WindowStyle Hidden -File scripts/run_workbench.ps1 -App`.
- Tests in `tests/test_workbench_start_script.py` (static checks for `-App`,
  host, profile, cleanup) and new `tests/test_workbench_shortcut_script.py`
  (creates a shortcut in a temp folder and reads its target back).
- `docs/workbench/USER_GUIDE.md` and `.th.md`: desktop app section, new exit
  codes, how keys reach a shortcut-started app.

## Validation

- `python -m pytest tests/test_workbench_start_script.py tests/test_workbench_shortcut_script.py tests/test_workbench_handin.py -q`
- Real run: start `-App` with a test port, confirm `/api/health` answers and
  an Edge app window process with the dedicated profile exists, close Edge,
  confirm the server process is gone and the port no longer answers.
- `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`
  (Gates 1-2).
- `git diff --cached --check`.

## Success criteria

All listed tests pass, the real run opens and closes cleanly with no
left-over server, and the guides document the feature in both languages.

## Risks

- Edge may hand a launch to an existing process; the dedicated profile and
  the wait-on-profile check cover that.
- `python` on PATH may be a launcher with a child process; the tree kill
  (`taskkill /T`) covers that.
- Keys set only in a terminal are not seen by a shortcut-started app.

## Non-goals

No pywebview, Electron, Tauri or .exe packaging; no UI code changes; no
change to the server, physics or simulation models.
