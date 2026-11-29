"""Workbench aero_lap_race executor and endpoint tests."""

from __future__ import annotations

import importlib.util
import re
import shutil
import tempfile
import time
import unittest
from pathlib import Path

from formula_ultimate.workbench.executors import (
    EXECUTORS,
    ModelInputError,
    run_aero_lap_study,
)
from formula_ultimate.workbench.studies import aero_lap_inputs, get_study, resolve_parameters


HAS_FASTAPI = all(importlib.util.find_spec(name) is not None for name in ("fastapi", "httpx"))
SHA = re.compile(r"^[0-9a-f]{64}$")
STUDY = get_study("aero_lap_race")


def run(parameters: dict | None = None, seed: int = 0):
    return run_aero_lap_study(STUDY, resolve_parameters(STUDY, parameters), seed)


class AeroLapStudyTests(unittest.TestCase):
    def test_schema(self) -> None:
        parameters = {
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
        self.assertEqual({p.name: p.unit for p in STUDY.parameters}, parameters)
        self.assertEqual([m.name for m in STUDY.metrics], [
            "race_time_s", "laps_completed", "first_lap_time_s", "best_lap_time_s",
            "fuel_used_l", "fuel_remaining_l", "maximum_speed_mps",
            "minimum_corner_speed_mps", "maximum_abs_energy_residual_j",
        ])
        self.assertEqual(
            {m.name: m.direction for m in STUDY.metrics},
            {
                "race_time_s": "minimize", "laps_completed": "maximize",
                "first_lap_time_s": "minimize", "best_lap_time_s": "minimize",
                "fuel_used_l": "minimize", "fuel_remaining_l": "maximize",
                "maximum_speed_mps": "maximize", "minimum_corner_speed_mps": "maximize",
                "maximum_abs_energy_residual_j": "minimize",
            },
        )
        self.assertEqual(STUDY.primary_metric, "race_time_s")
        self.assertIn("Level-0", STUDY.claim_level)
        self.assertIn("synthetic", STUDY.claim_level)
        self.assertIn("0.001 m^3", STUDY.description)
        self.assertLessEqual(STUDY.parameter("fuel_load_l").minimum, 1.0)
        self.assertGreaterEqual(STUDY.parameter("fuel_load_l").maximum, 200.0)
        self.assertLessEqual(STUDY.parameter("downforce_area_m2").minimum, 0.0)

    def test_default_run(self) -> None:
        result = EXECUTORS["aero_lap_race"](STUDY, STUDY.defaults(), 0)
        self.assertEqual((result.status, result.outcome), ("completed", "finished"))
        self.assertEqual(result.metrics["laps_completed"], 10.0)
        self.assertIsNotNone(result.metrics["race_time_s"])
        self.assertGreater(result.metrics["fuel_remaining_l"], 0.0)
        fuel_per_lap = result.metrics["fuel_used_l"] / result.metrics["laps_completed"]
        self.assertGreaterEqual(fuel_per_lap, 1.0)
        self.assertLessEqual(fuel_per_lap, 30.0)
        self.assertEqual(set(result.channels), {
            "distance_m", "speed_mps", "x_m", "y_m", "downforce_n",
            "fuel_remaining_l", "lap", "mass_kg",
        })
        for channel in result.channels.values():
            self.assertEqual(len(channel["values"]), len(result.time_s))
        self.assertGreater(max(result.channels["x_m"]["values"]) - min(result.channels["x_m"]["values"]), 100.0)
        self.assertGreater(max(result.channels["y_m"]["values"]) - min(result.channels["y_m"]["values"]), 100.0)
        self.assertAlmostEqual(max(result.channels["speed_mps"]["values"]), result.metrics["maximum_speed_mps"])

    def test_metrics_match_direct_model(self) -> None:
        from formula_ultimate.physics.aero_lap import simulate_aero_lap_race

        parameters = STUDY.defaults()
        direct = simulate_aero_lap_race(aero_lap_inputs(parameters))
        result = run()
        for name in ("race_time_s", "fuel_used_l", "maximum_abs_energy_residual_j"):
            self.assertEqual(result.metrics[name], getattr(direct, name))

    def test_fuel_exhaustion(self) -> None:
        result = run({"fuel_load_l": 1.0})
        self.assertEqual(result.outcome, "fuel_exhausted")
        self.assertIsNone(result.metrics["race_time_s"])
        self.assertEqual(result.metrics["fuel_remaining_l"], 0.0)
        self.assertLess(result.metrics["laps_completed"], 10.0)
        self.assertIn("fuel ran out", result.reason)

    def test_non_integer_laps_are_model_input_error(self) -> None:
        with self.assertRaises(ModelInputError) as context:
            run({"race_laps": 2.5})
        self.assertIn("race_laps", str(context.exception))

    def test_determinism(self) -> None:
        first, second = run(), run()
        self.assertEqual(first.metrics, second.metrics)
        self.assertEqual(first.time_s, second.time_s)
        self.assertEqual(first.channels, second.channels)

    def test_executor_mapping(self) -> None:
        self.assertIs(EXECUTORS["aero_lap_race"], run_aero_lap_study)


@unittest.skipUnless(HAS_FASTAPI, "FastAPI and httpx are not installed")
class AeroLapHttpTests(unittest.TestCase):
    def setUp(self) -> None:
        from fastapi.testclient import TestClient
        from formula_ultimate.workbench.app import create_app

        self.data_dir = Path(tempfile.mkdtemp(prefix="fu-workbench-aero-http-"))
        self.client = TestClient(create_app(self.data_dir))
        self.client.__enter__()

    def tearDown(self) -> None:
        self.client.__exit__(None, None, None)
        shutil.rmtree(self.data_dir, ignore_errors=True)

    def wait_for_run(self, run_id: str) -> dict:
        deadline = time.monotonic() + 120.0
        while time.monotonic() < deadline:
            body = self.client.get(f"/api/runs/{run_id}").json()
            if body["status"] in {"completed", "failed", "invalid"}:
                return body
            time.sleep(0.05)
        self.fail("run did not reach a terminal status")

    def submit(self, parameters: dict) -> dict:
        response = self.client.post(
            "/api/runs", json={"study_id": "aero_lap_race", "parameters": parameters, "seed": 0}
        )
        self.assertIn(response.status_code, (201, 202), response.text)
        return self.wait_for_run(response.json()["run_id"])

    def test_study_endpoints(self) -> None:
        studies = self.client.get("/api/studies")
        self.assertEqual(studies.status_code, 200)
        self.assertIn("aero_lap_race", {study["study_id"] for study in studies.json()})
        self.assertEqual(self.client.get("/api/studies/aero_lap_race").status_code, 200)

    def test_finished_run_and_telemetry(self) -> None:
        body = self.submit({"race_laps": 2})
        self.assertEqual((body["status"], body["outcome"]), ("completed", "finished"))
        self.assertRegex(body["result_sha256"], SHA)
        telemetry = self.client.get(f"/api/runs/{body['run_id']}/telemetry").json()
        self.assertIn("x_m", telemetry["channels"])
        self.assertLessEqual(len(telemetry["time_s"]), 5000)

    def test_invalid_runs(self) -> None:
        non_integer = self.submit({"race_laps": 2.5})
        self.assertEqual(non_integer["status"], "invalid")
        self.assertIn("race_laps", non_integer["error"])
        out_of_bounds = self.client.post(
            "/api/runs", json={"study_id": "aero_lap_race", "parameters": {"fuel_load_l": -5}}
        )
        self.assertEqual(out_of_bounds.status_code, 422)
        self.assertIn("fuel_load_l", out_of_bounds.json()["detail"])

    def test_default_run_is_downsampled(self) -> None:
        body = self.submit({})
        telemetry = self.client.get(f"/api/runs/{body['run_id']}/telemetry").json()
        self.assertLessEqual(len(telemetry["time_s"]), 5000)
        self.assertTrue(telemetry["downsampled"])


if __name__ == "__main__":
    unittest.main()
