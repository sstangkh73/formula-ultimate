"""Run manager: background execution, run states and persistence.

Each run is stored as ``<data_dir>/runs/<run_id>/run.json`` plus
``telemetry.json``. Files are written atomically. A new manager on the same
``data_dir`` reloads every run. A run that a stopped server left ``queued`` or
``running`` is shown as ``failed`` with an explanatory ``error``; that is done
in memory only, so a manager that is still finishing the run is never
overwritten.

``result_sha256`` is the SHA-256 of canonical JSON (sorted keys, no
whitespace) of the study id, model version, resolved parameters, seed,
outcome, metrics and full-resolution telemetry. Run ids and timestamps are
excluded, so equal inputs give equal hashes.
"""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import threading
import time
from typing import Any, Mapping
import uuid

from formula_ultimate.workbench import WORKBENCH_VERSION
from formula_ultimate.workbench.executors import (
    EXECUTORS,
    Executor,
    ModelInputError,
    StudyResult,
)
from formula_ultimate.workbench.studies import get_study, resolve_parameters

TERMINAL_STATUSES = frozenset({"completed", "failed", "invalid"})
ACTIVE_STATUSES = frozenset({"queued", "running"})
MAX_TELEMETRY_POINTS = 5000
INTERRUPTED_ERROR = "the server stopped before this run finished; start it again"


def _json_safe(value: Any) -> Any:
    """Replace non-finite floats with ``None`` so the JSON stays standard."""
    if isinstance(value, float):
        return value if math.isfinite(value) else None
    if isinstance(value, dict):
        return {str(k): _json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(v) for v in value]
    return value


def canonical_json(value: Any) -> str:
    return json.dumps(_json_safe(value), sort_keys=True, separators=(",", ":"), allow_nan=False)


def result_sha256(study_id: str, parameters: Mapping[str, float], seed: int, result: StudyResult) -> str:
    payload = {
        "study_id": study_id,
        "model_version": result.replay.get("model_version"),
        "parameters": dict(parameters),
        "seed": seed,
        "status": result.status,
        "outcome": result.outcome,
        "metrics": result.metrics,
        "time_s": result.time_s,
        "channels": result.channels,
    }
    return hashlib.sha256(canonical_json(payload).encode("utf-8")).hexdigest()


def downsample_indices(count: int, limit: int = MAX_TELEMETRY_POINTS) -> list[int]:
    """Evenly spaced, strictly increasing indices that keep the first and last sample."""
    if count <= limit:
        return list(range(count))
    if limit < 2:
        raise ValueError("limit must be at least 2")
    span = count - 1
    return [round(i * span / (limit - 1)) for i in range(limit)]


def downsample_telemetry(time_s: list[float], channels: Mapping[str, Mapping[str, Any]]) -> dict:
    indices = downsample_indices(len(time_s))
    return {
        "time_s": [time_s[i] for i in indices],
        "channels": {
            name: {"unit": channel["unit"], "values": [channel["values"][i] for i in indices]}
            for name, channel in channels.items()
        },
        "source_point_count": len(time_s),
        "downsampled": len(indices) < len(time_s),
    }


def _write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f"{path.name}.{uuid.uuid4().hex}.tmp")
    tmp.write_text(canonical_json(value), encoding="utf-8")
    os.replace(tmp, path)


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


class RunManager:
    def __init__(
        self,
        data_dir: str | Path,
        *,
        max_workers: int = 2,
        executors: Mapping[str, Executor] | None = None,
    ) -> None:
        self.runs_dir = Path(data_dir) / "runs"
        self.runs_dir.mkdir(parents=True, exist_ok=True)
        self._executors = dict(EXECUTORS if executors is None else executors)
        self._pool = ThreadPoolExecutor(max_workers=max_workers, thread_name_prefix="workbench-run")
        self._lock = threading.Lock()
        self._records: dict[str, dict[str, Any]] = {}
        self._load()

    # persistence ---------------------------------------------------------
    def _load(self) -> None:
        for path in sorted(self.runs_dir.glob("*/run.json")):
            try:
                record = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue  # a half-written or foreign file is not a run
            if not isinstance(record, dict) or "run_id" not in record:
                continue
            if record.get("status") in ACTIVE_STATUSES:
                record = {**record, "status": "failed", "error": INTERRUPTED_ERROR}
            record.setdefault("vehicle_id", None)
            record.setdefault("vehicle_name", None)
            self._records[record["run_id"]] = record

    def _save(self, record: dict[str, Any]) -> None:
        _write_json(self.runs_dir / record["run_id"] / "run.json", record)

    # public API ----------------------------------------------------------
    def submit(self, study_id: str, parameters: Mapping[str, Any] | None, seed: int, *, vehicle: Mapping[str, Any] | None = None) -> dict[str, Any]:
        """Validate and queue a run. Raises ``KeyError`` or ``ParameterValidationError``."""
        study = get_study(study_id)
        resolved = resolve_parameters(study, parameters)
        run_id = uuid.uuid4().hex
        replay = {
            "seed": int(seed),
            "model": study.model,
            "model_version": study.model_version,
            "workbench_version": WORKBENCH_VERSION,
        }
        if vehicle is not None:
            replay["vehicle_id"] = vehicle["vehicle_id"]
            replay["vehicle_sha256"] = vehicle["vehicle_sha256"]
        record = {
            "run_id": run_id,
            "study_id": study.study_id,
            "title": study.title,
            "status": "queued",
            "outcome": None,
            "reason": None,
            "parameters": resolved,
            "seed": int(seed),
            "metrics": {m.name: None for m in study.metrics},
            "primary_metric": study.primary_metric,
            "claim_level": study.claim_level,
            "replay": replay,
            "vehicle_id": None if vehicle is None else vehicle["vehicle_id"],
            "vehicle_name": None if vehicle is None else vehicle["name"],
            "residuals": {},
            "result_sha256": None,
            "error": None,
            "created_at": _now(),
            "started_at": None,
            "finished_at": None,
            "elapsed_s": None,
        }
        with self._lock:
            self._records[run_id] = record
            self._save(record)
        self._pool.submit(self._execute, run_id)
        return dict(record)

    def get(self, run_id: str) -> dict[str, Any]:
        with self._lock:
            return dict(self._records[run_id])

    def list(self) -> list[dict[str, Any]]:
        with self._lock:
            records = sorted(self._records.values(), key=lambda r: (r["created_at"], r["run_id"]))
            return [
                {
                    key: r.get(key)
                    for key in (
                        "run_id", "study_id", "title", "status", "outcome", "seed",
                        "primary_metric", "claim_level", "result_sha256", "error",
                        "created_at", "finished_at", "vehicle_id", "vehicle_name",
                    )
                }
                | {"primary_metric_value": r["metrics"].get(r["primary_metric"])}
                for r in records
            ]

    def telemetry(self, run_id: str) -> dict[str, Any]:
        record = self.get(run_id)  # KeyError for an unknown run
        path = self.runs_dir / run_id / "telemetry.json"
        if record["status"] not in TERMINAL_STATUSES or not path.is_file():
            return {"time_s": [], "channels": {}, "source_point_count": 0, "downsampled": False}
        return json.loads(path.read_text(encoding="utf-8"))

    def wait(self, run_id: str, timeout_s: float = 60.0) -> dict[str, Any]:
        deadline = time.monotonic() + timeout_s
        while True:
            record = self.get(run_id)
            if record["status"] in TERMINAL_STATUSES:
                return record
            if time.monotonic() > deadline:
                raise TimeoutError(f"run {run_id} still {record['status']} after {timeout_s} s")
            time.sleep(0.02)

    def shutdown(self) -> None:
        self._pool.shutdown(wait=True, cancel_futures=True)

    # execution -----------------------------------------------------------
    def _update(self, run_id: str, **changes: Any) -> dict[str, Any]:
        with self._lock:
            record = {**self._records[run_id], **changes}
            self._records[run_id] = record
            self._save(record)
            return record

    def _execute(self, run_id: str) -> None:
        record = self._update(run_id, status="running", started_at=_now())
        study = get_study(record["study_id"])
        started = time.perf_counter()
        try:
            result = self._executors[study.study_id](study, record["parameters"], record["seed"])
        except ModelInputError as exc:
            self._update(
                run_id, status="invalid", outcome="invalid", reason="model rejected its inputs",
                error=str(exc), finished_at=_now(), elapsed_s=time.perf_counter() - started,
            )
            return
        except Exception as exc:  # noqa: BLE001 - every failure must be observable
            self._update(
                run_id, status="failed", outcome="failed", reason="run raised an exception",
                error=f"{type(exc).__name__}: {exc}", finished_at=_now(),
                elapsed_s=time.perf_counter() - started,
            )
            return

        try:
            digest = result_sha256(study.study_id, record["parameters"], record["seed"], result)
            _write_json(self.runs_dir / run_id / "telemetry.json",
                        downsample_telemetry(result.time_s, result.channels))
        except Exception as exc:  # noqa: BLE001
            self._update(
                run_id, status="failed", outcome="failed", reason="result could not be stored",
                error=f"{type(exc).__name__}: {exc}", finished_at=_now(),
                elapsed_s=time.perf_counter() - started,
            )
            return

        metrics = {name: result.metrics.get(name) for name in record["metrics"]}
        nonfinite = sorted(
            name for name, value in metrics.items()
            if isinstance(value, float) and not math.isfinite(value)
        )
        self._update(
            run_id,
            status=result.status,
            outcome=result.outcome,
            reason=result.reason,
            metrics=_json_safe(metrics),
            nonfinite_metrics=nonfinite,
            replay={**record["replay"], **_json_safe(result.replay), "seed": record["seed"]},
            residuals=_json_safe(result.residuals),
            result_sha256=digest,
            error=result.error,
            finished_at=_now(),
            elapsed_s=time.perf_counter() - started,
        )


__all__ = [
    "MAX_TELEMETRY_POINTS",
    "RunManager",
    "TERMINAL_STATUSES",
    "canonical_json",
    "downsample_indices",
    "downsample_telemetry",
    "result_sha256",
]
