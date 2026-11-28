"""Persistent seeded optimization over workbench study parameters."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import copy
import json
import math
from pathlib import Path
import threading
import time
from typing import Any, Mapping
import uuid

import numpy

from formula_ultimate.workbench.runs import (
    RunManager,
    _now,
    _write_json,
)
from formula_ultimate.workbench.studies import (
    ParameterValidationError,
    get_study,
    resolve_parameters,
)


MAX_OPTIMIZATION_BUDGET = 200
MAX_OPTIMIZATION_VARIABLES = 8
INTERRUPTED_OPTIMIZATION_ERROR = (
    "the server stopped before this optimization finished; start it again"
)


class OptimizationValidationError(ValueError):
    """An optimization definition is structurally invalid."""


def _score(value: Any, status: str, direction: str) -> float:
    if status != "completed" or isinstance(value, bool):
        return math.inf
    if not isinstance(value, (int, float)) or not math.isfinite(float(value)):
        return math.inf
    return float(value) if direction == "minimize" else -float(value)


class OptimizationManager:
    def __init__(self, data_dir: str | Path, runs: RunManager, run_timeout_s: float = 3600.0) -> None:
        self.optimizations_dir = Path(data_dir) / "optimizations"
        self.optimizations_dir.mkdir(parents=True, exist_ok=True)
        self._runs = runs
        self._run_timeout_s = run_timeout_s
        self._lock = threading.Lock()
        self._records: dict[str, dict[str, Any]] = {}
        self._pool = ThreadPoolExecutor(max_workers=1, thread_name_prefix="workbench-opt")
        self._load()

    def _load(self) -> None:
        for path in sorted(self.optimizations_dir.glob("*.json")):
            try:
                record = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            if not isinstance(record, dict) or not isinstance(record.get("optimization_id"), str):
                continue
            if record.get("status") in {"queued", "running"}:
                record = {
                    **record,
                    "status": "failed",
                    "error": INTERRUPTED_OPTIMIZATION_ERROR,
                }
                _write_json(path, record)
            self._records[record["optimization_id"]] = record

    def _save(self, record: dict[str, Any]) -> None:
        _write_json(self.optimizations_dir / f"{record['optimization_id']}.json", record)

    def create(
        self,
        study_id: str,
        base_parameters: Mapping[str, Any] | None,
        variables: Any,
        budget: Any,
        seed: Any,
    ) -> dict[str, Any]:
        study = get_study(study_id)
        if isinstance(seed, bool) or not isinstance(seed, int):
            raise OptimizationValidationError("seed: must be an integer")
        if isinstance(budget, bool) or not isinstance(budget, int) or not 2 <= budget <= MAX_OPTIMIZATION_BUDGET:
            raise OptimizationValidationError(
                f"budget: must be an integer from 2 to {MAX_OPTIMIZATION_BUDGET}"
            )
        base = resolve_parameters(study, base_parameters)
        if not isinstance(variables, list) or not 1 <= len(variables) <= MAX_OPTIMIZATION_VARIABLES:
            raise OptimizationValidationError("variables: must be a list of 1 to 8 variables")

        variable_specs: list[dict[str, Any]] = []
        names: set[str] = set()
        for variable in variables:
            if not isinstance(variable, dict):
                raise OptimizationValidationError("variables: each variable must be an object")
            name = variable.get("name")
            if not isinstance(name, str):
                raise OptimizationValidationError("variables: name must be a string")
            try:
                spec = study.parameter(name)
            except KeyError:
                raise ParameterValidationError(
                    name, f"is not a parameter of study {study.study_id}"
                ) from None
            if name in names:
                raise OptimizationValidationError(f"variables: {name} appears twice")
            minimum = variable.get("minimum")
            maximum = variable.get("maximum")
            if (
                isinstance(minimum, bool)
                or isinstance(maximum, bool)
                or not isinstance(minimum, (int, float))
                or not isinstance(maximum, (int, float))
                or not math.isfinite(float(minimum))
                or not math.isfinite(float(maximum))
            ):
                raise ParameterValidationError(
                    name, "optimization minimum and maximum must be finite numbers"
                )
            minimum = float(minimum)
            maximum = float(maximum)
            if minimum >= maximum:
                raise ParameterValidationError(name, "optimization minimum must be below its maximum")
            if minimum < spec.minimum or maximum > spec.maximum:
                raise ParameterValidationError(
                    name,
                    f"optimization bounds [{minimum}, {maximum}] lie outside the study bounds "
                    f"[{spec.minimum}, {spec.maximum}] {spec.unit}",
                )
            names.add(name)
            variable_specs.append({"name": name, "unit": spec.unit, "minimum": minimum, "maximum": maximum})

        baseline = dict(base)
        projected: list[str] = []
        for variable in variable_specs:
            name = variable["name"]
            if baseline[name] < variable["minimum"]:
                baseline[name] = variable["minimum"]
                projected.append(name)
            elif baseline[name] > variable["maximum"]:
                baseline[name] = variable["maximum"]
                projected.append(name)

        optimization_id = uuid.uuid4().hex
        metric = study.metric(study.primary_metric)
        record = {
            "optimization_id": optimization_id,
            "study_id": study.study_id,
            "title": study.title,
            "metric": study.primary_metric,
            "metric_unit": metric.unit,
            "direction": metric.direction,
            "claim_level": study.claim_level,
            "algorithm": "seeded uniform exploration then (1+1) evolution strategy, numpy default_rng",
            "base_parameters": base,
            "variables": variable_specs,
            "projected_variables": projected,
            "baseline_parameters": baseline,
            "budget": budget,
            "seed": seed,
            "created_at": _now(),
            "started_at": None,
            "finished_at": None,
            "status": "queued",
            "error": None,
            "evaluations": [],
            "baseline": None,
            "best": None,
        }
        with self._lock:
            self._records[optimization_id] = record
            self._save(record)
        self._pool.submit(self._optimize, optimization_id)
        return self.get(optimization_id)

    def _update(self, optimization_id: str, **changes: Any) -> dict[str, Any]:
        with self._lock:
            record = {**self._records[optimization_id], **changes}
            self._records[optimization_id] = record
            self._save(record)
            return record

    def _best(self, record: dict[str, Any]) -> dict[str, Any] | None:
        evaluations = record["evaluations"]
        if not evaluations:
            return None
        selected = min(
            evaluations,
            key=lambda item: (_score(item["metric_value"], item["status"], record["direction"]), item["index"]),
        )
        return {
            field: selected[field]
            for field in ("index", "run_id", "parameters", "metric_value")
        }

    def _append_evaluation(self, optimization_id: str, evaluation: dict[str, Any]) -> None:
        with self._lock:
            record = self._records[optimization_id]
            evaluations = [*record["evaluations"], evaluation]
            updated = {**record, "evaluations": evaluations}
            if evaluation["phase"] == "baseline":
                updated["baseline"] = {
                    field: evaluation[field]
                    for field in ("index", "run_id", "parameters", "metric_value")
                }
            updated["best"] = self._best(updated)
            self._records[optimization_id] = updated
            self._save(updated)

    def _optimize(self, optimization_id: str) -> None:
        try:
            with self._lock:
                record = {**self._records[optimization_id], "status": "running", "started_at": _now()}
                self._records[optimization_id] = record
                self._save(record)
            variables = record["variables"]
            names = [item["name"] for item in variables]
            lows = numpy.array([item["minimum"] for item in variables], dtype=float)
            highs = numpy.array([item["maximum"] for item in variables], dtype=float)
            spans = highs - lows
            rng = numpy.random.default_rng(record["seed"])
            baseline_parameters = dict(record["baseline_parameters"])
            for item in variables:
                baseline_parameters[item["name"]] = float(baseline_parameters[item["name"]])

            def parameters_from_u(u: Any) -> tuple[dict[str, float], numpy.ndarray]:
                clipped = numpy.clip(numpy.asarray(u, dtype=float), 0.0, 1.0)
                values = lows + clipped * spans
                values = numpy.minimum(numpy.maximum(values, lows), highs)
                params = dict(baseline_parameters)
                for name, value in zip(names, values):
                    params[name] = float(value)
                return params, (values - lows) / spans

            def evaluate(parameters: dict[str, float], phase: str) -> dict[str, Any]:
                run = self._runs.submit(record["study_id"], parameters, record["seed"])
                run = self._runs.wait(run["run_id"], self._run_timeout_s)
                evaluation = {
                    "index": len(self._records[optimization_id]["evaluations"]),
                    "parameters": dict(parameters),
                    "run_id": run["run_id"],
                    "status": run["status"],
                    "outcome": run.get("outcome"),
                    "metric_value": run.get("metrics", {}).get(record["metric"]),
                    "result_sha256": run.get("result_sha256"),
                    "error": run.get("error"),
                    "phase": phase,
                }
                self._append_evaluation(optimization_id, evaluation)
                return evaluation

            baseline_u = numpy.array(
                [(baseline_parameters[name] - lo) / span for name, lo, span in zip(names, lows, spans)],
                dtype=float,
            )
            baseline_eval = evaluate(baseline_parameters, "baseline")
            n_explore = (record["budget"] - 1) // 2
            for _ in range(n_explore):
                params, _ = parameters_from_u(rng.random(len(names)))
                evaluate(params, "explore")

            with self._lock:
                incumbent = self._records[optimization_id]["best"]
                incumbent_score = _score(
                    incumbent["metric_value"],
                    self._records[optimization_id]["evaluations"][incumbent["index"]]["status"],
                    record["direction"],
                )
            incumbent_u = numpy.array(
                [(incumbent["parameters"][name] - lo) / span for name, lo, span in zip(names, lows, spans)],
                dtype=float,
            ) if incumbent else baseline_u
            sigma = 0.2
            for _ in range(record["budget"] - 1 - n_explore):
                if math.isinf(incumbent_score):
                    candidate_u = rng.random(len(names))
                else:
                    candidate_u = numpy.clip(incumbent_u + sigma * rng.standard_normal(len(names)), 0.0, 1.0)
                params, candidate_u = parameters_from_u(candidate_u)
                evaluation = evaluate(params, "refine")
                candidate_score = _score(evaluation["metric_value"], evaluation["status"], record["direction"])
                if candidate_score < incumbent_score:
                    incumbent_score = candidate_score
                    incumbent_u = candidate_u
                    sigma = min(0.5, sigma * 1.5)
                else:
                    sigma = max(1e-3, sigma * 0.6)

            self._update(optimization_id, status="completed", finished_at=_now())
        except Exception as exc:  # noqa: BLE001 - failure is part of the persisted API
            self._update(
                optimization_id,
                status="failed",
                error=f"{type(exc).__name__}: {exc}",
                finished_at=_now(),
            )

    def get(self, optimization_id: str) -> dict[str, Any]:
        with self._lock:
            record = copy.deepcopy(self._records[optimization_id])
        record["evaluation_count"] = len(record["evaluations"])
        return record

    def list(self) -> list[dict[str, Any]]:
        with self._lock:
            ids = sorted(
                self._records,
                key=lambda item: (self._records[item].get("created_at", ""), item),
            )
        results = []
        for optimization_id in ids:
            result = self.get(optimization_id)
            result.pop("evaluations", None)
            results.append(result)
        return results

    def wait(self, optimization_id: str, timeout_s: float = 60.0) -> dict[str, Any]:
        deadline = time.monotonic() + timeout_s
        while True:
            record = self.get(optimization_id)
            if record["status"] in {"completed", "failed", "invalid"}:
                return record
            if time.monotonic() > deadline:
                raise TimeoutError(f"optimization {optimization_id} still {record['status']} after {timeout_s} s")
            time.sleep(0.02)

    def shutdown(self) -> None:
        self._pool.shutdown(wait=True, cancel_futures=True)


__all__ = [
    "INTERRUPTED_OPTIMIZATION_ERROR",
    "MAX_OPTIMIZATION_BUDGET",
    "MAX_OPTIMIZATION_VARIABLES",
    "OptimizationManager",
    "OptimizationValidationError",
    "_score",
]
