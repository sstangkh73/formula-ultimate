"""Gate 3: vehicle models, downforce and fuel (Work 337).

Protected acceptance suite added by the project owner for plan Phase 8.
It tests public behaviour and closed-form physics only; see
auto-loop-workbench/GOAL.md, section "Vehicle models".
"""

from __future__ import annotations

import json
import math
import shutil
import struct
import tempfile
import time
import unittest
from pathlib import Path

TERMINAL = {"completed", "failed", "invalid"}
POLL_TIMEOUT_S = 300.0
G = 9.80665
STUDY = "aero_lap_race"
PARAMETER_UNITS = {
    "dry_mass_kg": "kg",
    "drag_area_m2": "m^2",
    "downforce_area_m2": "m^2",
    "tyre_friction_coefficient": "1",
    "maximum_power_w": "W",
    "rolling_resistance_coefficient": "1",
    "engine_efficiency": "1",
    "fuel_load_l": "L",
    "fuel_energy_density_j_per_l": "J/L",
    "fuel_density_kg_per_l": "kg/L",
    "race_laps": "1",
    "air_density_kg_per_m3": "kg/m^3",
    "distance_step_m": "m",
}
METRICS = {
    "race_time_s": "minimize",
    "laps_completed": "maximize",
    "first_lap_time_s": "minimize",
    "best_lap_time_s": "minimize",
    "fuel_used_l": "minimize",
    "fuel_remaining_l": "maximize",
    "maximum_speed_mps": "maximize",
    "minimum_corner_speed_mps": "maximize",
    "maximum_abs_energy_residual_j": "minimize",
}
TELEMETRY = {"distance_m", "speed_mps", "x_m", "y_m", "downforce_n", "fuel_remaining_l", "lap"}


def _client(data_dir: Path):
    from fastapi.testclient import TestClient

    from formula_ultimate.workbench.app import create_app

    return TestClient(create_app(data_dir))


def minimal_glb() -> bytes:
    """A valid binary glTF 2.0 file with only a JSON chunk."""
    payload = json.dumps({"asset": {"version": "2.0"}}).encode("utf-8")
    payload += b" " * ((4 - len(payload) % 4) % 4)
    chunk = struct.pack("<II", len(payload), 0x4E4F534A) + payload
    return struct.pack("<4sII", b"glTF", 2, 12 + len(chunk)) + chunk


def parse_glb(data: bytes) -> dict:
    magic, version, length = struct.unpack_from("<4sII", data, 0)
    if magic != b"glTF" or version != 2 or length != len(data):
        raise AssertionError(f"not a glb 2.0 file: {magic!r} {version} {length} {len(data)}")
    chunk_length, chunk_type = struct.unpack_from("<II", data, 12)
    if chunk_type != 0x4E4F534A:
        raise AssertionError("first chunk is not JSON")
    return json.loads(data[20 : 20 + chunk_length].decode("utf-8"))


class AeroLapPhysics(unittest.TestCase):
    """Closed-form checks of the public Level-0 physics functions."""

    def setUp(self) -> None:
        from formula_ultimate.physics import aero_lap

        self.model = aero_lap

    def test_corner_speed_without_downforce_is_sqrt_mu_g_r(self) -> None:
        for mu, radius in ((1.0, 50.0), (1.6, 120.0), (0.8, 15.0)):
            v = self.model.corner_speed_limit_mps(
                mass_kg=800.0, friction_coefficient=mu, downforce_area_m2=0.0,
                air_density_kg_per_m3=1.2, radius_m=radius,
            )
            self.assertAlmostEqual(v, math.sqrt(mu * G * radius), delta=1e-9 * v)

    def test_corner_speed_with_downforce_matches_closed_form(self) -> None:
        m, mu, cla, rho, r = 800.0, 1.5, 3.0, 1.2, 100.0
        v = self.model.corner_speed_limit_mps(
            mass_kg=m, friction_coefficient=mu, downforce_area_m2=cla,
            air_density_kg_per_m3=rho, radius_m=r,
        )
        expected = math.sqrt(mu * m * G * r / (m - 0.5 * mu * rho * cla * r))
        self.assertAlmostEqual(v, expected, delta=1e-9 * expected)
        # Force balance: lateral demand equals available grip.
        self.assertAlmostEqual(m * v * v / r, mu * (m * G + 0.5 * rho * cla * v * v), delta=1e-6 * m * v * v / r)
        self.assertGreater(v, math.sqrt(mu * G * r))

    def test_corner_speed_unbounded_when_downforce_dominates(self) -> None:
        v = self.model.corner_speed_limit_mps(
            mass_kg=500.0, friction_coefficient=2.0, downforce_area_m2=10.0,
            air_density_kg_per_m3=1.2, radius_m=1000.0,
        )
        self.assertTrue(math.isinf(v))

    def test_power_limited_top_speed_balances_power(self) -> None:
        m, p, cda, cla, crr, rho = 800.0, 4.0e5, 1.1, 3.0, 0.012, 1.2
        v = self.model.power_limited_top_speed_mps(
            mass_kg=m, power_w=p, drag_area_m2=cda, downforce_area_m2=cla,
            rolling_resistance_coefficient=crr, air_density_kg_per_m3=rho,
        )
        self.assertGreater(v, 0.0)
        resistive = 0.5 * rho * cda * v * v + crr * (m * G + 0.5 * rho * cla * v * v)
        self.assertAlmostEqual(resistive * v, p, delta=1e-6 * p)
        more_drag = self.model.power_limited_top_speed_mps(
            mass_kg=m, power_w=p, drag_area_m2=2 * cda, downforce_area_m2=cla,
            rolling_resistance_coefficient=crr, air_density_kg_per_m3=rho,
        )
        self.assertLess(more_drag, v)


class VehicleContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.data_dir = Path(tempfile.mkdtemp(prefix="fu-workbench-vehicles-"))
        cls.client = _client(cls.data_dir)
        cls.client.__enter__()
        cls._demo_run = None

    @classmethod
    def tearDownClass(cls) -> None:
        cls.client.__exit__(None, None, None)
        shutil.rmtree(cls.data_dir, ignore_errors=True)

    # helpers -------------------------------------------------------------
    def study(self) -> dict:
        response = self.client.get(f"/api/studies/{STUDY}")
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()

    def wait(self, path: str) -> dict:
        deadline = time.monotonic() + POLL_TIMEOUT_S
        while True:
            response = self.client.get(path)
            self.assertEqual(response.status_code, 200, response.text)
            body = response.json()
            if body["status"] in TERMINAL:
                return body
            if time.monotonic() > deadline:
                self.fail(f"{path} did not finish within {POLL_TIMEOUT_S} s")
            time.sleep(0.1)

    def start(self, parameters: dict | None = None, vehicle_id: str | None = "demo_vehicle") -> dict:
        body = {"study_id": STUDY, "parameters": parameters or {}, "seed": 0}
        if vehicle_id is not None:
            body["vehicle_id"] = vehicle_id
        response = self.client.post("/api/runs", json=body)
        self.assertIn(response.status_code, (201, 202), response.text)
        run = self.wait(f"/api/runs/{response.json()['run_id']}")
        self.assertEqual(run["status"], "completed", run)
        return run

    def demo(self) -> dict:
        response = self.client.get("/api/vehicles/demo_vehicle")
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()

    def demo_run(self) -> dict:
        if type(self)._demo_run is None:
            type(self)._demo_run = self.start()
        return type(self)._demo_run

    def vehicle_file(self, **changes) -> dict:
        body = {
            "format": "formula-ultimate-vehicle",
            "format_version": 1,
            "name": "Acceptance car",
            "description": "Synthetic test vehicle",
            "study_id": STUDY,
            "parameters": dict(self.demo()["parameters"]),
        }
        body.update(changes)
        return body

    # study ---------------------------------------------------------------
    def test_study_schema(self) -> None:
        study = self.study()
        self.assertIn("Level-0", study["claim_level"])
        self.assertIn("synthetic", study["claim_level"].lower())
        self.assertEqual(study["primary_metric"], "race_time_s")
        params = {p["name"]: p for p in study["parameters"]}
        for name, unit in PARAMETER_UNITS.items():
            self.assertIn(name, params)
            self.assertEqual(params[name]["unit"], unit, name)
            self.assertLessEqual(params[name]["minimum"], params[name]["default"])
            self.assertLessEqual(params[name]["default"], params[name]["maximum"])
        self.assertLessEqual(params["fuel_load_l"]["minimum"], 1.0)
        self.assertGreaterEqual(params["fuel_load_l"]["maximum"], 200.0)
        self.assertLessEqual(params["downforce_area_m2"]["minimum"], 0.0)
        metrics = {m["name"]: m["direction"] for m in study["metrics"]}
        for name, direction in METRICS.items():
            self.assertEqual(metrics.get(name), direction, name)

    # demo vehicle --------------------------------------------------------
    def test_demo_vehicle_record(self) -> None:
        listed = self.client.get("/api/vehicles")
        self.assertEqual(listed.status_code, 200, listed.text)
        self.assertIn("demo_vehicle", {v["vehicle_id"] for v in listed.json()})
        demo = self.demo()
        self.assertIn("Demo", demo["name"])
        self.assertTrue(demo["builtin"])
        self.assertTrue(demo["has_model"])
        self.assertEqual(demo["study_id"], STUDY)
        self.assertIn("Level-0", demo["claim_level"])
        self.assertRegex(demo["vehicle_sha256"], r"^[0-9a-f]{64}$")
        self.assertEqual(set(demo["parameters"]), {p["name"] for p in self.study()["parameters"]})
        self.assertEqual(self.client.get("/api/vehicles/no-such-vehicle").status_code, 404)

    def test_demo_vehicle_model_is_valid_glb(self) -> None:
        response = self.client.get("/api/vehicles/demo_vehicle/model")
        self.assertEqual(response.status_code, 200, response.text[:200])
        self.assertTrue(response.headers["content-type"].startswith("model/gltf-binary"))
        self.assertLessEqual(len(response.content), 2 * 1024 * 1024)
        document = parse_glb(response.content)
        self.assertEqual(document["asset"]["version"], "2.0")
        self.assertGreaterEqual(len(document.get("meshes", [])), 1)

    def test_demo_run_finishes_with_fuel_left(self) -> None:
        run = self.demo_run()
        metrics = run["metrics"]
        laps = self.demo()["parameters"]["race_laps"]
        self.assertEqual(run["outcome"], "finished")
        self.assertEqual(run["vehicle_id"], "demo_vehicle")
        self.assertIn("Demo", run["vehicle_name"])
        self.assertIn("Level-0", run["claim_level"])
        self.assertAlmostEqual(metrics["laps_completed"], laps)
        self.assertGreater(metrics["fuel_remaining_l"], 0.0)
        per_lap = metrics["fuel_used_l"] / laps
        self.assertGreaterEqual(per_lap, 1.0)
        self.assertLessEqual(per_lap, 30.0)
        for name in METRICS:
            self.assertTrue(math.isfinite(metrics[name]), name)
        self.assertLessEqual(metrics["best_lap_time_s"], metrics["first_lap_time_s"] + 1e-9)
        self.assertGreater(metrics["maximum_speed_mps"], metrics["minimum_corner_speed_mps"])

    def test_energy_residual_within_rounding(self) -> None:
        run = self.demo_run()
        params = self.demo()["parameters"]
        tractive_j = (
            run["metrics"]["fuel_used_l"] * params["fuel_energy_density_j_per_l"] * params["engine_efficiency"]
        )
        self.assertLessEqual(run["metrics"]["maximum_abs_energy_residual_j"], 1e-6 * tractive_j)

    def test_telemetry_traces_the_circuit(self) -> None:
        run = self.demo_run()
        response = self.client.get(f"/api/runs/{run['run_id']}/telemetry")
        self.assertEqual(response.status_code, 200, response.text)
        body = response.json()
        self.assertTrue(TELEMETRY <= set(body["channels"]), set(body["channels"]))
        n = len(body["time_s"])
        for channel in body["channels"].values():
            self.assertEqual(len(channel["values"]), n)
        x = [v for v in body["channels"]["x_m"]["values"] if v is not None]
        y = [v for v in body["channels"]["y_m"]["values"] if v is not None]
        self.assertGreater(max(x) - min(x), 100.0)
        self.assertGreater(max(y) - min(y), 100.0)
        speed = [v for v in body["channels"]["speed_mps"]["values"] if v is not None]
        self.assertAlmostEqual(max(speed), run["metrics"]["maximum_speed_mps"], delta=0.05 * max(speed))

    def test_determinism(self) -> None:
        self.assertEqual(self.start()["result_sha256"], self.demo_run()["result_sha256"])

    # experiments the owner named ----------------------------------------
    def test_less_downforce_lowers_corner_speed_and_raises_top_speed(self) -> None:
        base = self.demo_run()["metrics"]
        demo_cla = self.demo()["parameters"]["downforce_area_m2"]
        self.assertGreater(demo_cla, 0.0)
        low = self.start({"downforce_area_m2": 0.0})["metrics"]
        self.assertLess(low["minimum_corner_speed_mps"], base["minimum_corner_speed_mps"])
        self.assertGreaterEqual(low["maximum_speed_mps"], base["maximum_speed_mps"] - 1e-9)
        self.assertNotEqual(low["race_time_s"], base["race_time_s"])

    def test_more_fuel_is_heavier_and_slower_on_the_first_lap(self) -> None:
        base = self.demo_run()["metrics"]
        laps = self.demo()["parameters"]["race_laps"]
        per_lap = base["fuel_used_l"] / laps
        light = min(200.0, 2.0 * per_lap * 1.2 + 1.0)
        heavy = min(200.0, light + 60.0)
        light_run = self.start({"race_laps": 2, "fuel_load_l": light})
        heavy_run = self.start({"race_laps": 2, "fuel_load_l": heavy})
        self.assertEqual(light_run["outcome"], "finished")
        self.assertEqual(heavy_run["outcome"], "finished")
        self.assertGreater(heavy_run["metrics"]["first_lap_time_s"], light_run["metrics"]["first_lap_time_s"])
        self.assertGreater(heavy_run["metrics"]["fuel_remaining_l"], light_run["metrics"]["fuel_remaining_l"])

    def test_running_out_of_fuel_is_reported(self) -> None:
        base = self.demo_run()["metrics"]
        laps = self.demo()["parameters"]["race_laps"]
        per_lap = base["fuel_used_l"] / laps
        run = self.start({"fuel_load_l": max(1.0, 0.5 * per_lap)})
        self.assertEqual(run["outcome"], "fuel_exhausted")
        self.assertLess(run["metrics"]["laps_completed"], laps)
        self.assertAlmostEqual(run["metrics"]["fuel_remaining_l"], 0.0, delta=1e-9)
        self.assertIsNone(run["metrics"]["race_time_s"])

    def test_run_without_vehicle_uses_study_defaults(self) -> None:
        run = self.start(vehicle_id=None)
        self.assertIsNone(run["vehicle_id"])
        self.assertIsNone(run["vehicle_name"])
        defaults = {p["name"]: p["default"] for p in self.study()["parameters"]}
        self.assertEqual(run["parameters"], defaults)

    def test_run_vehicle_validation(self) -> None:
        unknown = self.client.post(
            "/api/runs", json={"study_id": STUDY, "vehicle_id": "no-such-vehicle", "parameters": {}, "seed": 0}
        )
        self.assertEqual(unknown.status_code, 404, unknown.text)
        wrong = self.client.post(
            "/api/runs", json={"study_id": "full_race", "vehicle_id": "demo_vehicle", "parameters": {}, "seed": 0}
        )
        self.assertEqual(wrong.status_code, 422, wrong.text)
        self.assertIn("vehicle_id", wrong.text)
        bad = self.client.post(
            "/api/runs",
            json={"study_id": STUDY, "vehicle_id": "demo_vehicle", "parameters": {"fuel_load_l": -5}, "seed": 0},
        )
        self.assertEqual(bad.status_code, 422, bad.text)
        self.assertIn("fuel_load_l", bad.text)

    # import, export, 3D model -------------------------------------------
    def test_import_export_round_trip(self) -> None:
        source = self.vehicle_file(name="Round trip car")
        source["parameters"]["downforce_area_m2"] = 1.0
        created = self.client.post("/api/vehicles", json=source)
        self.assertEqual(created.status_code, 201, created.text)
        record = created.json()
        self.assertFalse(record["builtin"])
        self.assertFalse(record["has_model"])
        self.assertEqual(record["parameters"]["downforce_area_m2"], 1.0)
        exported = self.client.get(f"/api/vehicles/{record['vehicle_id']}/export")
        self.assertEqual(exported.status_code, 200, exported.text)
        document = exported.json()
        self.assertEqual(document["format"], "formula-ultimate-vehicle")
        self.assertEqual(document["format_version"], 1)
        again = self.client.post("/api/vehicles", json=document)
        self.assertEqual(again.status_code, 201, again.text)
        self.assertEqual(again.json()["parameters"], record["parameters"])

    def test_missing_parameters_take_defaults(self) -> None:
        created = self.client.post("/api/vehicles", json=self.vehicle_file(name="Sparse car", parameters={"dry_mass_kg": 700.0}))
        self.assertEqual(created.status_code, 201, created.text)
        params = created.json()["parameters"]
        self.assertEqual(params["dry_mass_kg"], 700.0)
        defaults = {p["name"]: p["default"] for p in self.study()["parameters"]}
        self.assertEqual(set(params), set(defaults))
        self.assertEqual(params["fuel_load_l"], defaults["fuel_load_l"])

    def test_import_validation(self) -> None:
        cases = {
            "format": self.vehicle_file(format="something-else"),
            "format_version": self.vehicle_file(format_version=2),
            "name": self.vehicle_file(name=""),
            "study_id": self.vehicle_file(study_id="full_race"),
            "warp_drive": self.vehicle_file(parameters={"warp_drive": 1.0}),
            "dry_mass_kg": self.vehicle_file(parameters={"dry_mass_kg": "heavy"}),
            "fuel_load_l": self.vehicle_file(parameters={"fuel_load_l": 1.0e9}),
        }
        for field, body in cases.items():
            response = self.client.post("/api/vehicles", json=body)
            self.assertEqual(response.status_code, 422, f"{field}: {response.text}")
            self.assertIn(field, response.text, field)
        too_long = self.client.post("/api/vehicles", json=self.vehicle_file(name="x" * 201))
        self.assertEqual(too_long.status_code, 422, too_long.text)

    def test_model_upload_and_validation(self) -> None:
        created = self.client.post("/api/vehicles", json=self.vehicle_file(name="Model car"))
        vehicle_id = created.json()["vehicle_id"]
        self.assertEqual(self.client.get(f"/api/vehicles/{vehicle_id}/model").status_code, 404)
        headers = {"content-type": "model/gltf-binary"}
        good = minimal_glb()
        uploaded = self.client.put(f"/api/vehicles/{vehicle_id}/model", content=good, headers=headers)
        self.assertEqual(uploaded.status_code, 200, uploaded.text)
        self.assertTrue(uploaded.json()["has_model"])
        fetched = self.client.get(f"/api/vehicles/{vehicle_id}/model")
        self.assertEqual(fetched.status_code, 200)
        self.assertEqual(fetched.content, good)
        for bad in (b"not a model", good[:-4], b"glTF" + struct.pack("<II", 1, len(good)) + good[12:]):
            response = self.client.put(f"/api/vehicles/{vehicle_id}/model", content=bad, headers=headers)
            self.assertEqual(response.status_code, 422, response.text)
            self.assertIn("glb", response.text.lower())
        builtin = self.client.put("/api/vehicles/demo_vehicle/model", content=good, headers=headers)
        self.assertEqual(builtin.status_code, 409, builtin.text)
        missing = self.client.put("/api/vehicles/no-such-vehicle/model", content=good, headers=headers)
        self.assertEqual(missing.status_code, 404, missing.text)

    def test_persistence_and_delete(self) -> None:
        created = self.client.post("/api/vehicles", json=self.vehicle_file(name="Persistent car"))
        vehicle_id = created.json()["vehicle_id"]
        self.client.put(
            f"/api/vehicles/{vehicle_id}/model", content=minimal_glb(), headers={"content-type": "model/gltf-binary"}
        )
        with _client(self.data_dir) as second:
            record = second.get(f"/api/vehicles/{vehicle_id}")
            self.assertEqual(record.status_code, 200, record.text)
            self.assertTrue(record.json()["has_model"])
            self.assertEqual(second.get(f"/api/vehicles/{vehicle_id}/model").content, minimal_glb())
        self.assertEqual(self.client.delete("/api/vehicles/demo_vehicle").status_code, 409)
        self.assertEqual(self.client.delete(f"/api/vehicles/{vehicle_id}").status_code, 204)
        self.assertEqual(self.client.get(f"/api/vehicles/{vehicle_id}").status_code, 404)
        self.assertEqual(self.client.delete(f"/api/vehicles/{vehicle_id}").status_code, 404)

    def test_imported_vehicle_runs(self) -> None:
        created = self.client.post("/api/vehicles", json=self.vehicle_file(name="Runner car"))
        record = created.json()
        run = self.start({"race_laps": 1}, vehicle_id=record["vehicle_id"])
        self.assertEqual(run["vehicle_id"], record["vehicle_id"])
        self.assertEqual(run["vehicle_name"], "Runner car")
        expected = dict(record["parameters"], race_laps=1)
        self.assertEqual(run["parameters"], expected)


if __name__ == "__main__":
    unittest.main()
