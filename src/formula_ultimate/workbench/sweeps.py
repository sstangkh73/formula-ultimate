"""Persistent parameter sweeps for workbench studies."""

from __future__ import annotations

from itertools import product
import json
import math
from pathlib import Path
import threading
from typing import Any, Mapping
import uuid

from formula_ultimate.workbench.runs import (
    TERMINAL_STATUSES,
    RunManager,
    _now,
    _write_json,
)
from formula_ultimate.workbench.studies import (
    ParameterValidationError,
    get_study,
    resolve_parameters,
)


MAX_SWEEP_POINTS = 400


class SweepValidationError(ValueError):
    """A sweep definition is structurally invalid."""


class SweepManager:
    def __init__(self, data_dir: str | Path, runs: RunManager) -> None:
        self.sweeps_dir = Path(data_dir) / "sweeps"
        self.sweeps_dir.mkdir(parents=True, exist_ok=True)
        self._runs = runs
        self._lock = threading.Lock()
        self._records: dict[str, dict[str, Any]] = {}
        self._load()

    def _load(self) -> None:
        for path in sorted(self.sweeps_dir.glob("*.json")):
            try:
                record = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            if not isinstance(record, dict) or "sweep_id" not in record:
                continue
            self._records[record["sweep_id"]] = record

    def create(
        self,
        study_id: str,
        base_parameters: Mapping[str, Any] | None,
        axes: Any,
        seed: Any,
    ) -> dict[str, Any]:
        study = get_study(study_id)
        if isinstance(seed, bool) or not isinstance(seed, int):
            raise SweepValidationError("seed: must be an integer")
        base = resolve_parameters(study, base_parameters)
        if not isinstance(axes, list) or len(axes) not in (1, 2):
            raise SweepValidationError("axes: must be a list of 1 or 2 axes")

        axis_specs: list[tuple[str, list[Any]]] = []
        names: set[str] = set()
        for axis in axes:
            if not isinstance(axis, dict):
                raise SweepValidationError("axes: each axis must be an object")
            name = axis.get("name")
            if not isinstance(name, str):
                raise SweepValidationError("axes: parameter name must be a string")
            if name in names:
                raise SweepValidationError(f"axes: parameter {name} appears twice")
            try:
                study.parameter(name)
            except KeyError:
                raise ParameterValidationError(
                    name, f"is not a parameter of study {study.study_id}"
                ) from None
            values = axis.get("values")
            if not isinstance(values, list) or not values:
                raise SweepValidationError(f"axes: {name} values must be a non-empty list")
            names.add(name)
            axis_specs.append((name, values))

        size = math.prod(len(values) for _, values in axis_specs)
        if size > MAX_SWEEP_POINTS:
            raise SweepValidationError(
                f"axes: {size} grid points exceed the limit of {MAX_SWEEP_POINTS}"
            )

        resolved_axes: list[tuple[str, list[float]]] = []
        for name, values in axis_specs:
            resolved_values: list[float] = []
            for value in values:
                resolved = resolve_parameters(study, {**base, name: value})
                resolved_value = resolved[name]
                if any(float(existing) == float(resolved_value) for existing in resolved_values):
                    raise SweepValidationError(f"axes: {name} repeats value {resolved_value}")
                resolved_values.append(float(resolved_value))
            resolved_axes.append((name, resolved_values))

        point_definitions = []
        for cell in product(*(values for _, values in resolved_axes)):
            parameters = dict(base)
            for (name, _), value in zip(resolved_axes, cell):
                parameters[name] = float(value)
            run = self._runs.submit(study.study_id, parameters, seed)
            point_definitions.append({"parameters": parameters, "run_id": run["run_id"]})

        record = {
            "sweep_id": uuid.uuid4().hex,
            "study_id": study.study_id,
            "title": study.title,
            "metric": study.primary_metric,
            "metric_unit": study.metric(study.primary_metric).unit,
            "direction": study.metric(study.primary_metric).direction,
            "claim_level": study.claim_level,
            "base_parameters": base,
            "axes": [
                {"name": name, "unit": study.parameter(name).unit, "values": values}
                for name, values in resolved_axes
            ],
            "seed": seed,
            "created_at": _now(),
            "point_definitions": point_definitions,
        }
        with self._lock:
            self._records[record["sweep_id"]] = record
            _write_json(self.sweeps_dir / f"{record['sweep_id']}.json", record)
        return self.get(record["sweep_id"])

    def get(self, sweep_id: str) -> dict[str, Any]:
        with self._lock:
            record = dict(self._records[sweep_id])
        points = []
        counts: dict[str, int] = {}
        for index, definition in enumerate(record["point_definitions"]):
            try:
                run = self._runs.get(definition["run_id"])
                status = run["status"]
                point = {
                    "index": index,
                    "parameters": definition["parameters"],
                    "run_id": definition["run_id"],
                    "status": status,
                    "outcome": run.get("outcome"),
                    "metric_value": run.get("metrics", {}).get(record["metric"]),
                    "result_sha256": run.get("result_sha256"),
                    "error": run.get("error"),
                }
            except KeyError:
                status = "failed"
                point = {
                    "index": index,
                    "parameters": definition["parameters"],
                    "run_id": definition["run_id"],
                    "status": status,
                    "outcome": None,
                    "metric_value": None,
                    "result_sha256": None,
                    "error": "run record not found",
                }
            points.append(point)
            counts[status] = counts.get(status, 0) + 1

        statuses = [point["status"] for point in points]
        if all(status in TERMINAL_STATUSES for status in statuses):
            status = "completed"
        elif all(point_status == "queued" for point_status in statuses):
            status = "queued"
        else:
            status = "running"

        best = None
        candidates = []
        for point in points:
            value = point["metric_value"]
            if point["status"] != "completed" or isinstance(value, bool):
                continue
            if isinstance(value, (int, float)) and math.isfinite(float(value)):
                candidates.append(point)
        if candidates:
            key = lambda point: (float(point["metric_value"]), point["index"])
            if record["direction"] == "maximize":
                key = lambda point: (-float(point["metric_value"]), point["index"])
            selected = min(candidates, key=key)
            best = {
                field: selected[field]
                for field in ("index", "run_id", "parameters", "metric_value")
            }

        result = {key: value for key, value in record.items() if key != "point_definitions"}
        result.update({
            "status": status,
            "points": points,
            "counts": counts,
            "point_count": len(points),
            "best": best,
        })
        return result

    def list(self) -> list[dict[str, Any]]:
        with self._lock:
            ids = sorted(
                self._records,
                key=lambda sweep_id: (
                    self._records[sweep_id].get("created_at", ""), sweep_id
                ),
            )
        summaries = []
        for sweep_id in ids:
            summary = self.get(sweep_id)
            summary.pop("points", None)
            summaries.append(summary)
        return summaries


__all__ = ["MAX_SWEEP_POINTS", "SweepManager", "SweepValidationError"]
