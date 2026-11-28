"""Persistent, validated parameter setups for workbench studies."""

from __future__ import annotations

import json
from pathlib import Path
import threading
import uuid
from typing import Any, Mapping

from formula_ultimate.workbench.runs import _now, _write_json
from formula_ultimate.workbench.studies import get_study, resolve_parameters


class SetupValidationError(ValueError):
    """A setup name is invalid."""


class SetupStore:
    def __init__(self, data_dir: str | Path) -> None:
        self.setups_dir = Path(data_dir) / "setups"
        self.setups_dir.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._records: dict[str, dict[str, Any]] = {}
        self._load()

    def _load(self) -> None:
        for path in sorted(self.setups_dir.glob("*.json")):
            try:
                record = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            if not isinstance(record, dict) or "setup_id" not in record:
                continue
            self._records[record["setup_id"]] = record

    def create(
        self, name: str, study_id: str, parameters: Mapping[str, Any] | None
    ) -> dict[str, Any]:
        if not isinstance(name, str) or not name.strip() or len(name.strip()) > 200:
            raise SetupValidationError("name: must be a non-empty string of at most 200 characters")
        study = get_study(study_id)
        resolved = resolve_parameters(study, parameters)
        record = {
            "setup_id": uuid.uuid4().hex,
            "name": name.strip(),
            "study_id": study.study_id,
            "title": study.title,
            "parameters": resolved,
            "claim_level": study.claim_level,
            "created_at": _now(),
        }
        with self._lock:
            self._records[record["setup_id"]] = record
            _write_json(self.setups_dir / f"{record['setup_id']}.json", record)
        return dict(record)

    def get(self, setup_id: str) -> dict[str, Any]:
        with self._lock:
            return dict(self._records[setup_id])

    def list(self) -> list[dict[str, Any]]:
        with self._lock:
            records = sorted(
                self._records.values(), key=lambda record: (record["created_at"], record["setup_id"])
            )
            return [dict(record) for record in records]


__all__ = ["SetupStore", "SetupValidationError"]
