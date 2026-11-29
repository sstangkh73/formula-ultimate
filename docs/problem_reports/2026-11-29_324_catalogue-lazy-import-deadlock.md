# Problem report 324: concurrent catalogue requests deadlock the lazy physics import

Thai companion: `2026-11-29_324_catalogue-lazy-import-deadlock.th.md`

Status: Resolved (fixed in Work 324)

## Problem

When `/api/circuits` and `/api/corridors` are the first requests served by a
fresh workbench process and arrive at the same time, one of them fails with
HTTP 500. The server log shows:

```
_frozen_importlib._DeadlockError: deadlock detected by _ModuleLock('formula_ultimate.physics.corridor')
KeyError: 'formula_ultimate.physics'
```

## How it was found

Seen in the Gate 5 server log during Work 323. Reproduced without FastAPI by
`artifacts/repro324.py`: 8 threads behind a barrier call `list_circuits` and
`list_corridors` in a fresh interpreter. 3 of 3 runs printed both errors
above.

## Introduced in

`2f6e852` (Work 305), which added `src/formula_ultimate/workbench/catalogues.py`
with function-level imports of `formula_ultimate.physics.circuit` and
`formula_ultimate.physics.corridor`.

## Impact

The UI's first page load issues both catalogue requests in parallel, so the
Circuits browser or the corridor viewport can come up empty on a cold server.
A retry succeeds once the import has finished. No physics result is wrong.

## Root cause

FastAPI runs the sync endpoints in a thread pool. Thread A imports
`formula_ultimate.physics.circuit`, which first runs
`formula_ultimate/physics/__init__.py`; that file imports `.circuit` and then
`.corridor`. Thread B at the same time imports
`formula_ultimate.physics.corridor` directly. Each thread holds one module
lock and waits for the other, so importlib raises `_DeadlockError`; the
partially initialised package is then removed from `sys.modules`, giving the
`KeyError` in the other thread.

## Fix

Import the physics modules once, at module load of `catalogues.py`, instead
of inside the functions. Module load happens in the main thread when the app
is created, before any request thread exists.

## Regression test

`tests/test_workbench_catalogue_concurrency.py` starts a fresh interpreter
(subprocess) that calls `list_circuits` and `list_corridors` from 8 threads
behind a barrier and fails if any thread raised.
