"""Validated vehicle files and persistent vehicle models."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import struct
import threading
import uuid
from pathlib import Path
from typing import Any

from formula_ultimate.workbench.demo_model import build_demo_vehicle_glb
from formula_ultimate.workbench.runs import _now, _write_json, canonical_json
from formula_ultimate.workbench.studies import get_study, resolve_parameters


VEHICLE_FORMAT = "formula-ultimate-vehicle"
VEHICLE_FORMAT_VERSION = 1
VEHICLE_STUDIES = ("aero_lap_race",)
MAX_MODEL_BYTES = 25 * 1024 * 1024
GLB_MEDIA_TYPE = "model/gltf-binary"
DEMO_VEHICLE_ID = "demo_vehicle"


class VehicleValidationError(ValueError):
    """Raised when a vehicle document or GLB fails validation."""


class BuiltinVehicleError(Exception):
    """Raised when a caller tries to mutate the built-in demo vehicle."""


_DEMO_VEHICLE = {
    "format": VEHICLE_FORMAT,
    "format_version": VEHICLE_FORMAT_VERSION,
    "name": "Demo Level-0 car",
    "description": "Synthetic generic open-wheel car for Level-0 experiments; not a real car, team or brand.",
    "study_id": "aero_lap_race",
    "parameters": {
        "dry_mass_kg": 750.0, "drag_area_m2": 1.1, "downforce_area_m2": 3.0,
        "tyre_friction_coefficient": 1.6, "maximum_power_w": 400000.0,
        "rolling_resistance_coefficient": 0.012, "engine_efficiency": 0.30,
        "fuel_load_l": 50.0, "fuel_energy_density_j_per_l": 3.2e7,
        "fuel_density_kg_per_l": 0.75, "race_laps": 10.0,
        "air_density_kg_per_m3": 1.2, "distance_step_m": 5.0,
    },
}


def validate_vehicle_file(body: Any) -> dict:
    """Validate and normalize a vehicle file document."""
    if not isinstance(body, dict):
        raise VehicleValidationError("vehicle: must be a JSON object")
    allowed = {"format", "format_version", "name", "description", "study_id", "parameters"}
    for key in body:
        if key not in allowed:
            raise VehicleValidationError(f"{key}: is not a vehicle file field")
    if body.get("format") != VEHICLE_FORMAT:
        raise VehicleValidationError("format: must be 'formula-ultimate-vehicle'")
    if isinstance(body.get("format_version"), bool) or body.get("format_version") != 1:
        raise VehicleValidationError("format_version: must be 1")
    name = body.get("name")
    if not isinstance(name, str) or not name.strip() or len(name.strip()) > 200:
        raise VehicleValidationError(
            "name: must be a non-empty string of at most 200 characters"
        )
    description = body.get("description", "")
    if not isinstance(description, str) or len(description) > 2000:
        raise VehicleValidationError("description: must be a string of at most 2000 characters")
    study_id = body.get("study_id")
    if study_id not in VEHICLE_STUDIES:
        raise VehicleValidationError("study_id: must be one of aero_lap_race")
    parameters = resolve_parameters(get_study(study_id), body.get("parameters", {}))
    return {
        "format": VEHICLE_FORMAT,
        "format_version": VEHICLE_FORMAT_VERSION,
        "name": name.strip(),
        "description": description,
        "study_id": study_id,
        "parameters": parameters,
    }


DEMO_VEHICLE = validate_vehicle_file(_DEMO_VEHICLE)


def validate_glb(data: bytes, max_bytes: int = MAX_MODEL_BYTES) -> None:
    """Validate the fixed header and first JSON chunk of a binary glTF file."""
    if len(data) > max_bytes:
        raise VehicleValidationError("glb: larger than maximum size")
    if len(data) < 20:
        raise VehicleValidationError("glb: too short")
    magic, version, length = struct.unpack_from("<4sII", data)
    if magic != b"glTF":
        raise VehicleValidationError("glb: wrong magic")
    if version != 2:
        raise VehicleValidationError("glb: version must be 2")
    if length != len(data):
        raise VehicleValidationError("glb: header length does not match body")
    chunk_length, chunk_type = struct.unpack_from("<II", data, 12)
    if chunk_length + 20 > len(data):
        raise VehicleValidationError("glb: first chunk exceeds data")
    if chunk_type != 0x4E4F534A:
        raise VehicleValidationError("glb: first chunk must be JSON")


def vehicle_sha256(document: dict, model_bytes: bytes | None) -> str:
    """Return the canonical digest of a vehicle document and model digest."""
    model_hash = None if model_bytes is None else hashlib.sha256(model_bytes).hexdigest()
    return _vehicle_sha256_from_model_hash(document, model_hash)


def _vehicle_sha256_from_model_hash(document: dict, model_hash: str | None) -> str:
    """Return the vehicle digest when only the already-computed model hash is stored."""
    return hashlib.sha256(
        canonical_json({"vehicle": document, "model_sha256": model_hash}).encode()
    ).hexdigest()


class VehicleStore:
    """Store validated user vehicle files and their optional GLB models."""

    def __init__(self, data_dir: str | Path) -> None:
        self.vehicles_dir = Path(data_dir) / "vehicles"
        self.vehicles_dir.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._records: dict[str, dict] = {}
        self._demo_model: bytes | None = None
        self._demo_model_sha256: str | None = None
        self._load()

    @staticmethod
    def _document(record: dict) -> dict:
        return {key: record[key] for key in (
            "format", "format_version", "name", "description", "study_id", "parameters"
        )}

    def _load(self) -> None:
        """Load user records and hash each existing model exactly once."""
        for path in sorted(self.vehicles_dir.glob("*/vehicle.json")):
            try:
                record = json.loads(path.read_text(encoding="utf-8"))
                document = validate_vehicle_file(self._document(record))
                vehicle_id = record["vehicle_id"]
                model_path = path.parent / "model.glb"
                model = model_path.read_bytes() if model_path.is_file() else None
                self._records[vehicle_id] = {
                    **document,
                    "vehicle_id": vehicle_id,
                    "created_at": record.get("created_at"),
                    "model_sha256": None if model is None else hashlib.sha256(model).hexdigest(),
                }
            except (KeyError, OSError, TypeError, ValueError):
                continue

    def _demo_bytes(self) -> bytes:
        if self._demo_model is None:
            self._demo_model = build_demo_vehicle_glb()
            self._demo_model_sha256 = hashlib.sha256(self._demo_model).hexdigest()
        return self._demo_model

    def _record(self, record: dict, builtin: bool = False) -> dict:
        document = self._document(record)
        if builtin:
            self._demo_bytes()
            model_hash = self._demo_model_sha256
        else:
            model_hash = record["model_sha256"]
        study = get_study(document["study_id"])
        return {
            "vehicle_id": record["vehicle_id"],
            "name": document["name"],
            "description": document["description"],
            "study_id": document["study_id"],
            "parameters": dict(document["parameters"]),
            "builtin": builtin,
            "has_model": model_hash is not None,
            "claim_level": (
                study.claim_level
                + "; vehicle values are synthetic and generic, and the 3D model is display only"
            ),
            "vehicle_sha256": _vehicle_sha256_from_model_hash(document, model_hash),
            "created_at": record.get("created_at"),
        }

    def list(self) -> list[dict]:
        """Return the built-in vehicle followed by user vehicles."""
        with self._lock:
            demo = {**DEMO_VEHICLE, "vehicle_id": DEMO_VEHICLE_ID, "created_at": None}
            records = [self._record(demo, True)]
            records.extend(
                self._record(record) for record in sorted(
                    self._records.values(), key=lambda item: (item.get("created_at", ""), item["vehicle_id"])
                )
            )
            return records

    def get(self, vehicle_id: str) -> dict:
        """Return one vehicle record or raise ``KeyError``."""
        with self._lock:
            if vehicle_id == DEMO_VEHICLE_ID:
                return self._record({**DEMO_VEHICLE, "vehicle_id": DEMO_VEHICLE_ID, "created_at": None}, True)
            if vehicle_id not in self._records:
                raise KeyError(vehicle_id)
            return self._record(self._records[vehicle_id])

    def create(self, body: dict) -> dict:
        """Validate, persist, and return a new user vehicle."""
        document = validate_vehicle_file(body)
        vehicle_id = uuid.uuid4().hex
        record = {**document, "vehicle_id": vehicle_id, "created_at": _now(), "model_sha256": None}
        with self._lock:
            self._records[vehicle_id] = record
            _write_json(self.vehicles_dir / vehicle_id / "vehicle.json", record)
            return self._record(record)

    def export(self, vehicle_id: str) -> dict:
        """Return a fresh vehicle file document."""
        with self._lock:
            if vehicle_id == DEMO_VEHICLE_ID:
                return {**DEMO_VEHICLE, "parameters": dict(DEMO_VEHICLE["parameters"])}
            if vehicle_id not in self._records:
                raise KeyError(vehicle_id)
            document = self._document(self._records[vehicle_id])
            document["parameters"] = dict(document["parameters"])
            return document

    def get_model(self, vehicle_id: str) -> bytes:
        """Return a stored model or raise ``KeyError``."""
        with self._lock:
            if vehicle_id == DEMO_VEHICLE_ID:
                return self._demo_bytes()
            record = self._records.get(vehicle_id)
            if record is None or record["model_sha256"] is None:
                raise KeyError(vehicle_id)
            return (self.vehicles_dir / vehicle_id / "model.glb").read_bytes()

    def set_model(self, vehicle_id: str, data: bytes) -> dict:
        """Validate and atomically replace a user vehicle's model."""
        with self._lock:
            if vehicle_id == DEMO_VEHICLE_ID:
                raise BuiltinVehicleError(vehicle_id)
            if vehicle_id not in self._records:
                raise KeyError(vehicle_id)
            validate_glb(data)
            path = self.vehicles_dir / vehicle_id / "model.glb"
            temporary = path.with_name(f"model.glb.{uuid.uuid4().hex}.tmp")
            try:
                temporary.write_bytes(data)
                os.replace(temporary, path)
            finally:
                if temporary.exists():
                    temporary.unlink()
            record = self._records[vehicle_id]
            record["model_sha256"] = hashlib.sha256(data).hexdigest()
            _write_json(self.vehicles_dir / vehicle_id / "vehicle.json", record)
            return self._record(record)

    def delete(self, vehicle_id: str) -> None:
        """Delete a user vehicle and its directory."""
        with self._lock:
            if vehicle_id == DEMO_VEHICLE_ID:
                raise BuiltinVehicleError(vehicle_id)
            if vehicle_id not in self._records:
                raise KeyError(vehicle_id)
            shutil.rmtree(self.vehicles_dir / vehicle_id)
            del self._records[vehicle_id]
