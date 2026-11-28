"""Workbench digital_race executor and run endpoint (Work 305).

Executor and manager tests need only the standard library. HTTP tests skip
when FastAPI is absent, because CI installs only numpy.
"""

from __future__ import annotations

import importlib.util
import re
import shutil
import tempfile
import unittest
from pathlib import Path

from formula_ultimate.workbench.executors import (
    ModelInputError,
    digital_race_inputs,
    run_digital_race_study,
)
from formula_ultimate.workbench.runs import RunManager
from formula_ultimate.workbench.studies import get_study, resolve_parameters

HAS_FASTAPI = all(importlib.util.find_spec(name) is not None for name in ("fastapi", "httpx"))
SHA = re.compile(r"^[0-9a-f]{64}$")
STUDY = get_study("digital_race")


def run(parameters: dict | None = None, seed: int = 0):
    return run_digital_race_study(STUDY, resolve_parameters(STUDY, parameters), seed)


class DigitalRaceExecutorTests(unittest.TestCase):
    def test_default_race_finishes_with_closed_energy(self) -> None:
        result = run()
        self.assertEqual((result.status, result.outcome), ("completed", "finished"))
        inputs = digital_race_inputs(resolve_parameters(STUDY, {}), 0)
        circuit = inputs["circuit"]
        self.assertAlmostEqual(result.metrics["distance_m"], circuit.race_distance_m)
        self.assertEqual(result.metrics["completed_laps"], float(circuit.race_laps))
        self.assertGreater(result.metrics["race_time_s"], 0.0)
        remaining = result.channels["remaining_energy_j"]["values"][-1]
        self.assertAlmostEqual(
            result.metrics["consumed_energy_j"] + remaining,
            STUDY.parameter("initial_onboard_energy_j").default,
            delta=1.0e-3,
        )
        self.assertLess(abs(result.residuals["total_energy_accounting_residual_j"]), 1.0e-3)

    def test_telemetry_is_aligned_monotonic_and_ends_at_final_state(self) -> None:
        result = run()
        t = result.time_s
        self.assertEqual(t[0], 0.0)
        self.assertAlmostEqual(t[-1], result.metrics["race_time_s"])
        self.assertTrue(all(b >= a for a, b in zip(t, t[1:])))
        for name in ("distance_m", "speed_mps", "remaining_energy_j", "degradation", "damage"):
            self.assertIn(name, result.channels)
        for name, channel in result.channels.items():
            self.assertEqual(len(channel["values"]), len(t), name)
        self.assertEqual(result.channels["distance_m"]["values"][-1], result.metrics["distance_m"])
        self.assertEqual(result.channels["degradation"]["values"][-1], result.metrics["final_degradation"])

    def test_scenario_mapping_follows_the_schema(self) -> None:
        params = resolve_parameters(
            STUDY, {"pace_factor": 1.2, "weather_speed_multiplier": 0.8, "traffic_delay_s": 5.0}
        )
        inputs = digital_race_inputs(params, 3)
        scenario, circuit = inputs["scenario"], inputs["circuit"]
        self.assertEqual(len(scenario.strategy.lap_commands), circuit.race_laps)
        self.assertTrue(all(c.pace_factor == 1.2 for c in scenario.strategy.lap_commands))
        self.assertAlmostEqual(sum(s.lap_fraction for s in scenario.sectors), 1.0)
        weather_laps = {e.lap_index for e in scenario.weather_events}
        self.assertEqual(min(weather_laps), circuit.race_laps // 2)
        self.assertEqual(max(weather_laps), circuit.race_laps - 1)
        self.assertTrue(all(e.condition.speed_multiplier == 0.8 for e in scenario.weather_events))
        self.assertEqual([(e.lap_index, e.sector_index, e.condition.delay_s)
                          for e in scenario.traffic_events], [(1, 0, 5.0)])
        self.assertEqual(inputs["control"].random_seed, 3)

    def test_traffic_delay_and_slow_weather_cost_time(self) -> None:
        base = run()
        delayed = run({"traffic_delay_s": 30.0})
        wet = run({"weather_speed_multiplier": 0.8})
        self.assertAlmostEqual(delayed.metrics["race_time_s"] - base.metrics["race_time_s"], 30.0, places=6)
        self.assertGreater(wet.metrics["race_time_s"], base.metrics["race_time_s"])

    def test_wear_limit_ends_the_race_without_race_time(self) -> None:
        result = run({"pace_factor": 1.5, "degradation_per_m": 1.0e-5})
        self.assertEqual((result.status, result.outcome), ("completed", "failed"))
        self.assertEqual(result.replay["failure_mode"], "degradation")
        self.assertIsNone(result.metrics["race_time_s"])
        self.assertEqual(result.metrics["final_degradation"], 1.0)

    def test_seeded_reliability_failure_is_deterministic_and_seed_sensitive(self) -> None:
        params = {"base_reliability_hazard_per_s": 1.0e-3}
        a, b, c = run(params, 0), run(params, 0), run(params, 1)
        self.assertEqual(a.replay["failure_mode"], "reliability")
        self.assertEqual(a.metrics, b.metrics)
        self.assertEqual(a.time_s, b.time_s)
        self.assertNotEqual(a.metrics["distance_m"], c.metrics["distance_m"])

    def test_model_input_rejection_is_a_model_input_error(self) -> None:
        # A degradation limit below the bounds cannot come through the schema;
        # call the executor directly to check the error path.
        params = dict(resolve_parameters(STUDY, {}), degradation_limit=0.0)
        with self.assertRaises(ModelInputError) as ctx:
            run_digital_race_study(STUDY, params, 0)
        self.assertIn("DigitalRaceInputError", str(ctx.exception))


class DigitalRaceManagerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.data_dir = Path(tempfile.mkdtemp(prefix="fu-workbench-digital-"))
        self.manager = RunManager(self.data_dir)

    def tearDown(self) -> None:
        self.manager.shutdown()
        shutil.rmtree(self.data_dir, ignore_errors=True)

    def test_run_completes_with_hash_replay_and_telemetry(self) -> None:
        record = self.manager.wait(self.manager.submit("digital_race", {}, 0)["run_id"])
        self.assertEqual(record["status"], "completed", record)
        self.assertEqual(record["outcome"], "finished")
        self.assertRegex(record["result_sha256"], SHA)
        self.assertEqual(record["replay"]["seed"], 0)
        self.assertEqual(record["replay"]["model_version"], "digital-race-level0-v1")
        self.assertIn("Level-0", record["claim_level"])
        telemetry = self.manager.telemetry(record["run_id"])
        self.assertGreater(len(telemetry["time_s"]), 1)
        again = self.manager.wait(self.manager.submit("digital_race", {}, 0)["run_id"])
        self.assertEqual(again["result_sha256"], record["result_sha256"])


@unittest.skipUnless(HAS_FASTAPI, "FastAPI and httpx are not installed")
class DigitalRaceHttpTests(unittest.TestCase):
    def setUp(self) -> None:
        from fastapi.testclient import TestClient

        from formula_ultimate.workbench.app import create_app

        self.data_dir = Path(tempfile.mkdtemp(prefix="fu-workbench-digital-http-"))
        self.client = TestClient(create_app(self.data_dir))
        self.client.__enter__()

    def tearDown(self) -> None:
        self.client.__exit__(None, None, None)
        shutil.rmtree(self.data_dir, ignore_errors=True)

    def test_run_over_http(self) -> None:
        response = self.client.post(
            "/api/runs", json={"study_id": "digital_race", "parameters": {"pace_factor": 1.1}, "seed": 2}
        )
        self.assertEqual(response.status_code, 202, response.text)
        run_id = response.json()["run_id"]
        self.client.app.state.runs.wait(run_id)
        body = self.client.get(f"/api/runs/{run_id}").json()
        self.assertEqual(body["status"], "completed", body)
        self.assertEqual(body["parameters"]["pace_factor"], 1.1)
        telemetry = self.client.get(f"/api/runs/{run_id}/telemetry").json()
        self.assertIn("speed_mps", telemetry["channels"])

    def test_out_of_bounds_pace_is_rejected(self) -> None:
        response = self.client.post(
            "/api/runs", json={"study_id": "digital_race", "parameters": {"pace_factor": 3.0}}
        )
        self.assertEqual(response.status_code, 422)
        self.assertIn("pace_factor", response.json()["detail"])


if __name__ == "__main__":
    unittest.main()
