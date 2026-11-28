"""Comparison of completed or attempted workbench runs."""

from __future__ import annotations

import math
from numbers import Real
from typing import Any

from formula_ultimate.workbench.studies import get_study

MAX_COMPARE_RUNS = 10


class CompareError(ValueError):
    """Run records cannot be compared under the workbench contract."""


def _finite_real(value: Any) -> Real | None:
    if isinstance(value, bool) or not isinstance(value, Real):
        return None
    try:
        return value if math.isfinite(value) else None
    except (TypeError, ValueError):
        return None


def _values(records: list[dict], source: str, name: str) -> list[Real | None]:
    return [_finite_real(record.get(source, {}).get(name)) for record in records]


def _deltas(values: list[Real | None]) -> list[Real | None]:
    first = values[0]
    return [value - first if value is not None and first is not None else None for value in values]


def compare_runs(records: list[dict]) -> dict:
    if len(records) < 2:
        raise CompareError("run_ids: need at least 2 runs")
    if len(records) > MAX_COMPARE_RUNS:
        raise CompareError(f"run_ids: cannot compare more than {MAX_COMPARE_RUNS} runs")
    study_id = records[0].get("study_id")
    study_ids = [record.get("study_id") for record in records]
    if any(value != study_id for value in study_ids[1:]):
        raise CompareError(f"run_ids: runs belong to different studies: {', '.join(map(str, study_ids))}")
    study = get_study(study_id)
    metrics = {}
    for spec in study.metrics:
        values = _values(records, "metrics", spec.name)
        metrics[spec.name] = {
            "unit": spec.unit,
            "direction": spec.direction,
            "values": values,
            "delta_from_first": _deltas(values),
        }
    parameters = {}
    for spec in study.parameters:
        values = _values(records, "parameters", spec.name)
        parameters[spec.name] = {
            "unit": spec.unit,
            "values": values,
            "delta_from_first": _deltas(values),
        }
    return {
        "study_id": study.study_id,
        "claim_level": study.claim_level,
        "primary_metric": study.primary_metric,
        "run_ids": [record.get("run_id") for record in records],
        "statuses": [record.get("status") for record in records],
        "outcomes": [record.get("outcome") for record in records],
        "metrics": metrics,
        "parameters": parameters,
    }


__all__ = ["CompareError", "MAX_COMPARE_RUNS", "compare_runs"]
