# Problem report 343: per-lap residual list is shown as non-finite

Thai companion: `2026-11-30_343_residual-list-shown-non-finite.th.md`

Status: Resolved (fixed in Work 343)

## Problem

The Residuals tab shows `lap_energy_residuals_j` of `aero_lap_race` in red.

## How it was found

Reviewing frames of the recorded demo video, 2026-11-30.

## Introduced in

The scalar-only helper came with `e2eb470` (Work 315); the executor that
reports a list came with `d59c6ff` (Work 339).

## Impact

Valid results look wrong (the largest value was below 2e-7 J; the display
tolerance is 1 J). Display only; no physics or stored result changed.

## Root cause

The executor reports one residual per lap as a list. `stateFor` in
`ui/src/results/residuals.ts` treats any non-number as `non_finite`.

## Why tests did not catch it

The unit tests used scalar residuals only.

## Fix and regression test

A list row now shows and judges its worst element; a non-finite element still
marks the row `non_finite`. The new test in `residuals.test.ts` failed before
the fix (`value: NaN`, `state: non_finite`) and passes after it.
