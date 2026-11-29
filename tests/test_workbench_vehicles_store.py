"""Regression tests for the workbench vehicle store, API, tools, and demo GLB."""

from __future__ import annotations

import base64
import hashlib
import importlib.util
import json
import math
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


HAS_FASTAPI = all(
    importlib.util.find_spec(name) is not None for name in ("fastapi", "httpx")
)

if HAS_FASTAPI:
    from fastapi.testclient import TestClient

    from formula_ultimate.workbench.app import create_app
    from formula_ultimate.workbench.demo_model import build_demo_vehicle_glb
    from formula_ultimate.workbench.tools import ToolContext, execute_tool
    from formula_ultimate.workbench.vehicles import (
        BuiltinVehicleError,
        DEMO_VEHICLE,
        VehicleStore,
        validate_glb,
        validate_vehicle_file,
        vehicle_sha256,
    )


def minimal_glb() -> bytes:
    """Return a valid JSON-only binary glTF 2.0 document."""
    payload = b'{"asset":{"version":"2.0"}}'
    payload += b" " * (-len(payload) % 4)
    chunk = struct.pack("<II", len(payload), 0x4E4F534A) + payload
    return struct.pack("<4sII", b"glTF", 2, 12 + len(chunk)) + chunk


def parse_glb(data: bytes) -> tuple[dict, bytes]:
    """Parse both GLB chunks and return the JSON document and BIN bytes."""
    magic, version, length = struct.unpack_from("<4sII", data)
    assert magic == b"glTF"
    assert version == 2
    assert length == len(data)
    json_length, json_type = struct.unpack_from("<II", data, 12)
    assert json_type == 0x4E4F534A
    json_start = 20
    document = json.loads(data[json_start:json_start + json_length].decode())
    bin_header = json_start + json_length
    bin_length, bin_type = struct.unpack_from("<II", data, bin_header)
    assert bin_type == 0x004E4942
    bin_start = bin_header + 8
    assert bin_start + bin_length == len(data)
    return document, data[bin_start:bin_start + bin_length]


def accessor_values(document: dict, binary: bytes, accessor_index: int) -> list[tuple]:
    """Decode a VEC3 or SCALAR accessor from the BIN chunk."""
    accessor = document["accessors"][accessor_index]
    view = document["bufferViews"][accessor["bufferView"]]
    component = {5126: ("f", 4), 5123: ("H", 2)}[accessor["componentType"]]
    components = {"SCALAR": 1, "VEC3": 3}[accessor["type"]]
    start = view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
    fmt = f"<{components}{component[0]}"
    size = component[1] * components
    return [struct.unpack_from(fmt, binary, start + index * size) for index in range(accessor["count"])]


@unittest.skipUnless(HAS_FASTAPI, "FastAPI and httpx are not installed")
class VehicleStoreTests(unittest.TestCase):
    """Test every vehicle-store contract case independently."""

    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp(prefix="fu-workbench-vehicles-store-"))
        self.app = None
        self.client = None
        if any(token in self._testMethodName for token in ("demo_record", "http_", "tools_")):
            self.app = create_app(self.root)
            self.client = TestClient(self.app)
            self.client.__enter__()

    def tearDown(self) -> None:
        if self.client is not None:
            self.client.__exit__(None, None, None)
        shutil.rmtree(self.root, ignore_errors=True)

    def vehicle_file(self, **changes: object) -> dict:
        """Return a short valid vehicle file with optional replacements."""
        body = {
            "format": "formula-ultimate-vehicle",
            "format_version": 1,
            "name": "Test car",
            "description": "",
            "study_id": "aero_lap_race",
            "parameters": {"race_laps": 1},
        }
        body.update(changes)
        return body

    def test_demo_glb_parser_and_accessor_invariants(self) -> None:
        document, binary = parse_glb(build_demo_vehicle_glb())
        self.assertEqual(document["asset"]["version"], "2.0")
        self.assertGreaterEqual(len(document["meshes"]), 9)
        names = {node["name"] for node in document["nodes"]}
        self.assertTrue({"chassis", "wheel_front_left", "wheel_front_right", "wheel_rear_left", "wheel_rear_right"} <= names)
        for view in document["bufferViews"]:
            start = view.get("byteOffset", 0)
            self.assertEqual(start % 4, 0)
            self.assertLessEqual(start + view["byteLength"], len(binary))
        for accessor in document["accessors"]:
            view = document["bufferViews"][accessor["bufferView"]]
            component_size = {5126: 4, 5123: 2}[accessor["componentType"]]
            components = {"SCALAR": 1, "VEC3": 3}[accessor["type"]]
            self.assertLessEqual(accessor["count"] * component_size * components, view["byteLength"])
        for mesh in document["meshes"]:
            primitive = mesh["primitives"][0]
            positions = accessor_values(document, binary, primitive["attributes"]["POSITION"])
            normals = accessor_values(document, binary, primitive["attributes"]["NORMAL"])
            indices = accessor_values(document, binary, primitive["indices"])
            position_accessor = document["accessors"][primitive["attributes"]["POSITION"]]
            self.assertEqual([min(axis) for axis in zip(*positions)], position_accessor["min"])
            self.assertEqual([max(axis) for axis in zip(*positions)], position_accessor["max"])
            for normal in normals:
                self.assertAlmostEqual(math.sqrt(sum(value * value for value in normal)), 1.0, delta=1e-6)
            for index in indices:
                self.assertLess(index[0], len(positions))

    def test_demo_geometry_is_closed_oriented_and_sized(self) -> None:
        document, binary = parse_glb(build_demo_vehicle_glb())
        for mesh in document["meshes"]:
            primitive = mesh["primitives"][0]
            positions = accessor_values(document, binary, primitive["attributes"]["POSITION"])
            normals = accessor_values(document, binary, primitive["attributes"]["NORMAL"])
            indices = [value[0] for value in accessor_values(document, binary, primitive["indices"])]
            edges: dict[tuple, int] = {}
            volume = 0.0
            for offset in range(0, len(indices), 3):
                a, b, c = (positions[indices[offset + index]] for index in range(3))
                ab = tuple(b[index] - a[index] for index in range(3))
                ac = tuple(c[index] - a[index] for index in range(3))
                cross = (ab[1] * ac[2] - ab[2] * ac[1], ab[2] * ac[0] - ab[0] * ac[2], ab[0] * ac[1] - ab[1] * ac[0])
                self.assertGreater(sum(value * value for value in cross), 0.0)
                length = math.sqrt(sum(value * value for value in cross))
                expected = tuple(value / length for value in cross)
                self.assertEqual(normals[indices[offset]], normals[indices[offset + 1]])
                for value, expected_value in zip(normals[indices[offset]], expected):
                    self.assertAlmostEqual(value, expected_value, delta=1e-6)
                points = [tuple(round(value, 7) for value in point) for point in (a, b, c)]
                for first, second in zip(points, points[1:] + points[:1]):
                    edges[(first, second)] = edges.get((first, second), 0) + 1
                volume += sum(a[index] * (b[(index + 1) % 3] * c[(index + 2) % 3] - b[(index + 2) % 3] * c[(index + 1) % 3]) for index in range(3)) / 6.0
            for (first, second), count in edges.items():
                self.assertEqual(count, 1)
                self.assertEqual(edges.get((second, first)), 1)
            self.assertGreater(volume, 0.0)
            if mesh["name"] == "chassis":
                self.assertAlmostEqual(volume, 1.5 * 0.34 * 3.8, delta=1e-6)
        all_positions = []
        for mesh in document["meshes"]:
            primitive = mesh["primitives"][0]
            all_positions.extend(accessor_values(document, binary, primitive["attributes"]["POSITION"]))
        self.assertGreaterEqual(max(point[2] for point in all_positions) - min(point[2] for point in all_positions), 4.0)
        self.assertLessEqual(max(point[2] for point in all_positions) - min(point[2] for point in all_positions), 6.0)
        self.assertGreaterEqual(max(point[0] for point in all_positions) - min(point[0] for point in all_positions), 1.5)
        self.assertLessEqual(max(point[0] for point in all_positions) - min(point[0] for point in all_positions), 2.5)
        self.assertGreaterEqual(min(point[1] for point in all_positions), -1e-9)

    def test_demo_is_deterministic_and_small(self) -> None:
        first = build_demo_vehicle_glb()
        self.assertEqual(first, build_demo_vehicle_glb())
        self.assertLessEqual(len(first), 2 * 1024 * 1024)

    def test_validate_glb_accepts_minimal_and_demo(self) -> None:
        validate_glb(minimal_glb())
        validate_glb(build_demo_vehicle_glb())

    def test_validate_glb_rejects_all_bad_headers(self) -> None:
        good = build_demo_vehicle_glb()
        bad = [b"", b"xxxx" + good[4:], good[:4] + struct.pack("<I", 1) + good[8:], good[:-1]]
        bad.append(good[:12] + struct.pack("<II", 4, 0x004E4942) + b"abcd")
        bad.append(good[:12] + struct.pack("<II", len(good), 0x4E4F534A) + good[20:])
        for data in bad:
            with self.assertRaisesRegex(ValueError, "^glb:"):
                validate_glb(data)
        with self.assertRaisesRegex(ValueError, "^glb:"):
            validate_glb(good, max_bytes=100)

    def test_validate_vehicle_file_rejects_each_field_case(self) -> None:
        cases = [
            (None, "vehicle"),
            (self.vehicle_file(extra=1), "extra"),
            (self.vehicle_file(format="x"), "format"),
            (self.vehicle_file(format_version=2), "format_version"),
            (self.vehicle_file(format_version=True), "format_version"),
            (self.vehicle_file(name=""), "name"),
            (self.vehicle_file(name="   "), "name"),
            (self.vehicle_file(name="x" * 201), "name"),
            (self.vehicle_file(name=5), "name"),
            (self.vehicle_file(description=5), "description"),
            (self.vehicle_file(study_id="full_race"), "study_id"),
            (self.vehicle_file(parameters={"unknown": 1}), "unknown"),
            (self.vehicle_file(parameters={"race_laps": "one"}), "race_laps"),
            (self.vehicle_file(parameters={"race_laps": 1000}), "race_laps"),
        ]
        for body, field in cases:
            with self.assertRaisesRegex(ValueError, f"^{field}:"):
                validate_vehicle_file(body)

    def test_validate_vehicle_file_strips_and_resolves_defaults(self) -> None:
        result = validate_vehicle_file(self.vehicle_file(name="  Test  "))
        self.assertEqual(result["name"], "Test")
        self.assertEqual(result["description"], "")
        self.assertEqual(len(result["parameters"]), 13)

    def test_store_create_list_export_and_copy_parameters(self) -> None:
        store = VehicleStore(self.root)
        record = store.create(self.vehicle_file())
        self.assertEqual(store.list()[0]["vehicle_id"], "demo_vehicle")
        exported = store.export(record["vehicle_id"])
        self.assertEqual(exported["parameters"], record["parameters"])
        exported["parameters"]["race_laps"] = 99
        self.assertNotEqual(store.get(record["vehicle_id"])["parameters"]["race_laps"], 99)

    def test_store_persists_model_hash_and_deletes_directory(self) -> None:
        store = VehicleStore(self.root)
        record = store.create(self.vehicle_file())
        store.set_model(record["vehicle_id"], minimal_glb())
        reloaded = VehicleStore(self.root)
        before = reloaded.get(record["vehicle_id"])
        self.assertEqual(reloaded.get_model(record["vehicle_id"]), minimal_glb())
        self.assertTrue(before["has_model"])
        self.assertEqual(before["vehicle_sha256"], reloaded.get(record["vehicle_id"])["vehicle_sha256"])
        reloaded.delete(record["vehicle_id"])
        self.assertFalse((self.root / "vehicles" / record["vehicle_id"]).exists())

    def test_store_builtin_and_unknown_protection(self) -> None:
        store = VehicleStore(self.root)
        with self.assertRaises(BuiltinVehicleError):
            store.set_model("demo_vehicle", b"")
        with self.assertRaises(BuiltinVehicleError):
            store.delete("demo_vehicle")
        with self.assertRaises(KeyError):
            store.get("missing")
        record = store.create(self.vehicle_file())
        with self.assertRaises(KeyError):
            store.get_model(record["vehicle_id"])

    def test_vehicle_sha256_changes_for_parameter_and_model(self) -> None:
        document = validate_vehicle_file(self.vehicle_file())
        original = vehicle_sha256(document, None)
        self.assertEqual(original, vehicle_sha256(document, None))
        changed = {**document, "parameters": {**document["parameters"], "race_laps": 2.0}}
        self.assertNotEqual(original, vehicle_sha256(changed, None))
        self.assertNotEqual(original, vehicle_sha256(document, minimal_glb()))

    def test_demo_record_is_builtin_generic_and_resolved(self) -> None:
        record = self.client.get("/api/vehicles/demo_vehicle").json()
        self.assertTrue(record["builtin"])
        self.assertTrue(record["has_model"])
        self.assertIn("Demo", record["name"])
        self.assertIn("Level-0", record["claim_level"])
        self.assertEqual(record["parameters"], DEMO_VEHICLE["parameters"])

    def test_http_vehicle_run_merges_missing_parameters_and_replay(self) -> None:
        created = self.client.post("/api/vehicles", json=self.vehicle_file(parameters={"downforce_area_m2": 1.0})).json()
        response = self.client.post("/api/runs", json={"study_id": "aero_lap_race", "vehicle_id": created["vehicle_id"]})
        self.assertEqual(response.status_code, 202)
        run = response.json()
        self.assertEqual(run["parameters"], created["parameters"])
        self.assertEqual(run["vehicle_name"], created["name"])
        self.assertEqual(run["replay"]["vehicle_sha256"], created["vehicle_sha256"])

    def test_http_vehicle_run_override_and_summary(self) -> None:
        created = self.client.post("/api/vehicles", json=self.vehicle_file()).json()
        run = self.client.post("/api/runs", json={"study_id": "aero_lap_race", "vehicle_id": created["vehicle_id"], "parameters": {"race_laps": 1}}).json()
        self.assertEqual(run["parameters"]["race_laps"], 1.0)
        self.assertTrue(any(item["vehicle_id"] == created["vehicle_id"] for item in self.client.get("/api/runs").json()))

    def test_http_vehicle_validation_and_unknowns(self) -> None:
        self.assertEqual(self.client.post("/api/runs", json={"study_id": "aero_lap_race", "vehicle_id": 5}).status_code, 422)
        self.assertEqual(self.client.post("/api/runs", json={"study_id": "aero_lap_race", "vehicle_id": "demo_vehicle", "parameters": []}).status_code, 422)
        self.assertEqual(self.client.post("/api/runs", json={"study_id": "nope", "vehicle_id": "demo_vehicle"}).status_code, 404)
        self.assertEqual(self.client.post("/api/runs", json={"study_id": "aero_lap_race", "vehicle_id": "missing"}).status_code, 404)

    def test_http_model_routes_and_delete_statuses(self) -> None:
        record = self.client.post("/api/vehicles", json=self.vehicle_file()).json()
        bad = self.client.put(f"/api/vehicles/{record['vehicle_id']}/model", content=b"")
        self.assertEqual(bad.status_code, 422)
        self.assertIn("glb", bad.text)
        deleted = self.client.delete(f"/api/vehicles/{record['vehicle_id']}")
        self.assertEqual(deleted.status_code, 204)
        self.assertEqual(deleted.content, b"")
        self.assertEqual(self.client.delete(f"/api/vehicles/{record['vehicle_id']}").status_code, 404)

    def test_tools_cover_vehicle_model_operations(self) -> None:
        names = {item["name"] for item in self.client.get("/api/assistant/tools").json()}
        expected = {"list_vehicles", "get_vehicle", "import_vehicle", "export_vehicle", "delete_vehicle", "get_vehicle_model_info", "upload_vehicle_model"}
        self.assertTrue(expected <= names)
        tools = {tool.name: tool for tool in self.app.state.assistant_tools}
        record = self.client.post("/api/vehicles", json=self.vehicle_file()).json()
        context = ToolContext(self.app)
        encoded = base64.b64encode(minimal_glb()).decode()
        uploaded = execute_tool(context, tools, "upload_vehicle_model", {"vehicle_id": record["vehicle_id"], "glb_base64": encoded})
        self.assertTrue(uploaded["result"]["data"]["has_model"])
        bad = execute_tool(context, tools, "upload_vehicle_model", {"vehicle_id": record["vehicle_id"], "glb_base64": 5})
        self.assertIn("glb_base64", bad["error"])
        demo = execute_tool(context, tools, "upload_vehicle_model", {"vehicle_id": "demo_vehicle", "glb_base64": encoded})
        self.assertIn("409", demo["error"])
        info = execute_tool(context, tools, "get_vehicle_model_info", {"vehicle_id": record["vehicle_id"]})
        self.assertEqual(info["result"]["data"]["size_bytes"], len(minimal_glb()))
        self.assertEqual(info["result"]["data"]["sha256"], hashlib.sha256(minimal_glb()).hexdigest())
        self.assertNotIn("bytes", info["result"]["data"])
        execute_tool(context, tools, "delete_vehicle", {"vehicle_id": record["vehicle_id"]})
        missing = execute_tool(context, tools, "get_vehicle", {"vehicle_id": record["vehicle_id"]})
        self.assertIn("404", missing["error"])

    def test_script_writes_identical_glb(self) -> None:
        output = self.root / "x.glb"
        subprocess.run([sys.executable, "scripts/make_demo_vehicle_glb.py", "--output", str(output)], cwd=Path(__file__).parents[1], check=True)
        self.assertEqual(output.read_bytes(), build_demo_vehicle_glb())


if __name__ == "__main__":
    unittest.main()
