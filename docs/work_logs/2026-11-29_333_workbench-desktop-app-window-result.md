# Work 333 Result: open the workbench as a desktop app window

Plan: `2026-11-29_333_workbench-desktop-app-window-plan.md`

Status: Completed

Work was done in the owner session (the loop had already exited with its goal
met). Claude wrote the code.

## Files changed

- `scripts/run_workbench.ps1`: new `-App` switch (Edge app window,
  background server, health wait, stale-only rebuild, reuse of a running
  server, server tree stop when the window closes, popup errors, exit codes 6
  and 7). The non-App path is unchanged apart from passing the static
  directory through `$StaticDir`.
- `scripts/install_workbench_shortcut.ps1` (new): creates
  `Formula Ultimate Workbench.lnk` (default Desktop) running
  `pwsh -NoProfile -WindowStyle Hidden -File scripts/run_workbench.ps1 -App -Port <Port>`.
- `tests/test_workbench_start_script.py`: 3 new static tests for `-App`.
- `tests/test_workbench_shortcut_script.py` (new): 5 tests, including one
  that creates a real shortcut in a temp folder and reads it back.
- `docs/workbench/USER_GUIDE.md` and `.th.md`: desktop program section.
- This plan and result, in English and Thai.

## Decisions

- Dedicated Edge profile in `<DataDir>/edge-app-profile` so the window is
  not merged into the user's normal Edge, and the script can tell when the
  window is closed by waiting until no `msedge.exe` uses that profile.
- `taskkill /T /F` stops the server tree, in case `python` is a launcher.
- API keys: the shortcut cannot see terminal `$env:` keys; the guide shows
  how to set a user environment variable. Nothing key-related is written by
  the scripts.

## Validation

- `python -m pytest tests/test_workbench_start_script.py tests/test_workbench_shortcut_script.py auto-loop-workbench/acceptance/test_workbench_handin.py -q`
  -> `19 passed` (first run had 1 failure in the new shortcut test: the read-back
  command passed the path through `$args`, which `-Command` does not set;
  fixed by embedding the quoted path).
- Real run: `run_workbench.ps1 -App -Port 8799 -DataDir <scratchpad>/appdata333`
  -> `/api/health` answered after 1 s; an Edge process with
  `--app=http://127.0.0.1:8799/` and the dedicated profile existed; its window
  title was `Formula Ultimate Workbench`. After `CloseMainWindow()`: 0 Edge
  processes with the profile, 0 server processes, the runner exited, and the
  port no longer answered.
- `pwsh -NoProfile -File auto-loop-workbench/verify.ps1 -RegressionOnly`
  -> first run Gate 2 failed: `Missing Thai companion for .pytest_cache\README.md`,
  a cache folder created by the pytest run above. The cache was deleted and the
  rerun passed: `Ran 1315 tests`, `OK (skipped=11)`, `REGRESSION GATES PASSED (1-2)`, exit 0.

## Limitations

- The double-click path from the real Desktop shortcut was not clicked by a
  person; the shortcut contents were verified by the test and the `-App` path
  by the real run above.
- The reuse-existing-server branch and exit 6 (no Edge) were not exercised.
- Windows and Edge only; other platforms use the plain mode and any browser.

## Follow-up

- None required. Optional: a custom icon file instead of the Edge icon.
