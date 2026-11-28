"""Workbench corridor_lap executor and endpoint tests (Work 306)."""

from __future__ import annotations

import importlib.util
import shutil
import tempfile
import time
import unittest
from pathlib import Path

from formula_ultimate.workbench.executors import (
    EXECUTORS,
    corridor_lap_inputs,
    run_corridor_lap_study,
)
from formula_ultimate.workbench.studies import get_study, resolve_parameters

HAS_FASTAPI = all(importlib.util.find_spec(name) is not None for name in ("fastapi", "httpx"))
STUDY = get_study("corridor_lap")


def run(parameters: dict | None = None, seed: int = 0):
    return run_corridor_lap_study(STUDY, resolve_parameters(STUDY, parameters), seed)


class CorridorLapExecutorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.default = run()

    def test_default_lap_finishes_and_telemetry_is_closed(self) -> None:
        result = self.default
        self.assertEqual((result.status, result.outcome, result.reason), ("completed", "finished", "lap_complete"))
        self.assertGreater(result.metrics["lap_time_s"], 20.0)
        self.assertLess(result.metrics["lap_time_s"], 25.0)
        self.assertLessEqual(result.metrics["maximum_relative_energy_residual"], 1.0e-3)
        self.assertEqual(result.time_s[0], 0.0)
        self.assertTrue(all(b >= a for a, b in zip(result.time_s, result.time_s[1:])))
        self.assertIn("x_m", result.channels)
        self.assertIn("y_m", result.channels)
        for channel in result.channels.values():
            self.assertEqual(len(channel["values"]), len(result.time_s))
        self.assertLess(
            ((result.channels["x_m"]["values"][-1] - result.channels["x_m"]["values"][0]) ** 2
             + (result.channels["y_m"]["values"][-1] - result.channels["y_m"]["values"][0]) ** 2) ** 0.5,
            0.5,
        )
        self.assertAlmostEqual(result.channels["x_m"]["values"][0], 0.0)
        self.assertAlmostEqual(result.channels["y_m"]["values"][0], 0.0)

    def test_metrics_include_schema_metrics(self) -> None:
        self.assertTrue({metric.name for metric in STUDY.metrics}.issubset(self.default.metrics))

    def test_zero_gains_do_not_finish(self) -> None:
        # Without steering feedback the lap must not finish; the model reports
        # its own DNF reason (observed: differential_branch_overspeed).
        result = run({"heading_gain": 0.0, "cross_track_gain_rad_per_m": 0.0})
        self.assertEqual((result.status, result.outcome), ("completed", "DNF"))
        self.assertNotIn(result.reason, {"", "lap_complete"})
        self.assertIsNone(result.metrics["lap_time_s"])
        self.assertLess(result.time_s[-1], self.default.time_s[-1])

    def test_short_timeout_is_dnf(self) -> None:
        result = run({"timeout_s": 5.0})
        self.assertEqual((result.status, result.outcome, result.reason), ("completed", "DNF", "timeout"))
        self.assertIsNone(result.metrics["lap_time_s"])

    def test_inputs_apply_lap_parameters(self) -> None:
        params = resolve_parameters(
            STUDY, {"throttle": 0.4, "time_step_s": 0.004, "heading_gain": 0.8}
        )
        inputs = corridor_lap_inputs(params, 17)
        self.assertEqual(inputs["config"].throttle, 0.4)
        self.assertEqual(inputs["config"].time_step_s, 0.004)
        self.assertEqual(inputs["config"].controller.heading_gain, 0.8)

    def test_executor_mapping(self) -> None:
        self.assertIs(EXECUTORS["corridor_lap"], run_corridor_lap_study)


@unittest.skipUnless(HAS_FASTAPI, "FastAPI and httpx are not installed")
class CorridorLapHttpTests(unittest.TestCase):
    def setUp(self) -> None:
        from fastapi.testclient import TestClient
        from formula_ultimate.workbench.app import create_app

        self.data_dir = Path(tempfile.mkdtemp(prefix="fu-workbench-corridor-http-"))
        self.client = TestClient(create_app(self.data_dir))
        self.client.__enter__()

    def tearDown(self) -> None:
        self.client.__exit__(None, None, None)
        shutil.rmtree(self.data_dir, ignore_errors=True)

    def test_run_over_http(self) -> None:
        response = self.client.post(
            "/api/runs",
            json={"study_id": "corridor_lap", "parameters": {"timeout_s": 5.0}, "seed": 0},
        )
        self.assertIn(response.status_code, (201, 202), response.text)
        run_id = response.json()["run_id"]
        deadline = time.monotonic() + 120.0
        while time.monotonic() < deadline:
            body = self.client.get(f"/api/runs/{run_id}").json()
            if body["status"] in {"completed", "invalid", "failed"}:
                break
            time.sleep(0.05)
        self.assertEqual(body["status"], "completed", body)
        telemetry = self.client.get(f"/api/runs/{run_id}/telemetry").json()
        self.assertIn("x_m", telemetry["channels"])
        self.assertIn("y_m", telemetry["channels"])
        self.assertEqual(len(telemetry["time_s"]), len(telemetry["channels"]["x_m"]["values"]))
        self.assertEqual(len(telemetry["time_s"]), len(telemetry["channels"]["y_m"]["values"]))


if __name__ == "__main__":
    unittest.main()
