"""Workbench run manager and run endpoints for full_race (Work 304).

Manager tests need only the standard library and numpy. HTTP tests skip when
FastAPI is absent, because CI installs only numpy.
"""

from __future__ import annotations

import importlib.util
import json
import re
import shutil
import tempfile
import unittest
from pathlib import Path

from formula_ultimate.workbench.executors import EXECUTORS, ModelInputError, StudyNotMappedError, StudyResult
from formula_ultimate.workbench.runs import (
    INTERRUPTED_ERROR,
    MAX_TELEMETRY_POINTS,
    RunManager,
    downsample_indices,
)
from formula_ultimate.workbench.studies import ParameterValidationError, get_study

HAS_FASTAPI = all(importlib.util.find_spec(name) is not None for name in ("fastapi", "httpx"))
SHA = re.compile(r"^[0-9a-f]{64}$")


class _TempDir(unittest.TestCase):
    def setUp(self) -> None:
        self.data_dir = Path(tempfile.mkdtemp(prefix="fu-workbench-runs-"))
        self.managers: list[RunManager] = []

    def tearDown(self) -> None:
        for manager in self.managers:
            manager.shutdown()
        shutil.rmtree(self.data_dir, ignore_errors=True)

    def manager(self, **kwargs) -> RunManager:
        manager = RunManager(self.data_dir, **kwargs)
        self.managers.append(manager)
        return manager


class DownsampleTests(unittest.TestCase):
    def test_short_series_is_kept(self) -> None:
        self.assertEqual(downsample_indices(5), [0, 1, 2, 3, 4])

    def test_long_series_keeps_ends_and_limit(self) -> None:
        indices = downsample_indices(12345)
        self.assertEqual(len(indices), MAX_TELEMETRY_POINTS)
        self.assertEqual(indices[0], 0)
        self.assertEqual(indices[-1], 12344)
        self.assertTrue(all(b > a for a, b in zip(indices, indices[1:])))


class FullRaceRunTests(_TempDir):
    def test_default_run_completes_with_metrics_and_replay(self) -> None:
        manager = self.manager()
        queued = manager.submit("full_race", {}, 0)
        self.assertEqual(queued["status"], "queued")
        run = manager.wait(queued["run_id"])
        self.assertEqual(run["status"], "completed", run)
        self.assertEqual(run["outcome"], "finished")
        self.assertIsNone(run["error"])
        self.assertIn("Level-0", run["claim_level"])
        self.assertRegex(run["result_sha256"], SHA)
        self.assertEqual(run["replay"]["seed"], 0)
        self.assertEqual(run["replay"]["model_version"], "race-level0-v1")
        self.assertEqual(set(run["parameters"]), {p.name for p in get_study("full_race").parameters})
        metrics = run["metrics"]
        self.assertGreater(metrics["race_time_s"], 0.0)
        self.assertAlmostEqual(
            metrics["remaining_energy_j"] + metrics["consumed_energy_j"],
            run["parameters"]["initial_onboard_energy_j"],
            delta=1.0e-3,
        )
        self.assertLess(metrics["maximum_abs_energy_residual_j"], 1.0e-3)

    def test_telemetry_channels_are_aligned_and_monotonic(self) -> None:
        manager = self.manager()
        run = manager.wait(manager.submit("full_race", {}, 0)["run_id"])
        body = manager.telemetry(run["run_id"])
        t = body["time_s"]
        self.assertGreater(len(t), 1)
        self.assertLessEqual(len(t), MAX_TELEMETRY_POINTS)
        self.assertEqual(t[0], 0.0)
        self.assertAlmostEqual(t[-1], run["metrics"]["race_time_s"])
        self.assertTrue(all(b >= a for a, b in zip(t, t[1:])))
        for name in ("speed_mps", "remaining_energy_j", "distance_m", "temperature_k"):
            self.assertIn(name, body["channels"])
        for name, channel in body["channels"].items():
            self.assertEqual(len(channel["values"]), len(t), name)
        energy = body["channels"]["remaining_energy_j"]["values"]
        self.assertEqual(energy[0], run["parameters"]["initial_onboard_energy_j"])
        self.assertEqual(energy[-1], run["metrics"]["remaining_energy_j"])

    def test_long_run_telemetry_is_downsampled(self) -> None:
        manager = self.manager()
        run = manager.wait(manager.submit("full_race", {"time_step_s": 0.5}, 0)["run_id"])
        self.assertEqual(run["status"], "completed", run)
        self.assertGreater(run["replay"]["step_count"], MAX_TELEMETRY_POINTS)
        body = manager.telemetry(run["run_id"])
        self.assertTrue(body["downsampled"])
        self.assertEqual(len(body["time_s"]), MAX_TELEMETRY_POINTS)
        self.assertEqual(body["source_point_count"], run["replay"]["step_count"] + 1)

    def test_same_inputs_same_hash_and_change_changes_hash(self) -> None:
        manager = self.manager()
        a = manager.wait(manager.submit("full_race", {}, 7)["run_id"])
        b = manager.wait(manager.submit("full_race", {}, 7)["run_id"])
        c = manager.wait(manager.submit("full_race", {"commanded_tractive_force_n": 6000.0}, 7)["run_id"])
        self.assertNotEqual(a["run_id"], b["run_id"])
        self.assertEqual(a["result_sha256"], b["result_sha256"])
        self.assertNotEqual(a["result_sha256"], c["result_sha256"])

    def test_unfinished_race_has_no_race_time(self) -> None:
        manager = self.manager()
        run = manager.wait(
            manager.submit("full_race", {"initial_onboard_energy_j": 1.0e8}, 0)["run_id"]
        )
        self.assertEqual(run["status"], "completed", run)
        self.assertEqual(run["outcome"], "depleted")
        self.assertIsNone(run["metrics"]["race_time_s"])
        self.assertGreater(run["metrics"]["distance_m"], 0.0)

    def test_validation_errors_are_raised_before_queueing(self) -> None:
        manager = self.manager()
        with self.assertRaises(KeyError):
            manager.submit("no_such_study", {}, 0)
        with self.assertRaises(ParameterValidationError) as ctx:
            manager.submit("full_race", {"commanded_tractive_force_n": 1.0e9}, 0)
        self.assertEqual(ctx.exception.parameter, "commanded_tractive_force_n")
        self.assertEqual(manager.list(), [])


class ObservableFailureTests(_TempDir):
    def test_thermal_failure_is_a_completed_run_with_failed_outcome(self) -> None:
        # No cooling and high waste heat on a small heat capacity: the model
        # reports a physical thermal failure, which is a valid result.
        manager = self.manager()
        run = manager.wait(
            manager.submit(
                "full_race",
                {"heat_capacity_j_per_k": 1.0e4, "passive_conductance_w_per_k": 0.0,
                 "active_conductance_w_per_k": 0.0, "waste_heat_power_w": 200000.0},
                0,
            )["run_id"]
        )
        self.assertEqual(run["status"], "completed", run)
        self.assertEqual(run["outcome"], "failed")
        self.assertIsNone(run["metrics"]["race_time_s"])

    def test_model_input_rejection_becomes_invalid(self) -> None:
        def rejects(study, parameters, seed):
            raise ModelInputError("RaceInputError: time_step_s must be > 0")

        manager = self.manager(executors={**EXECUTORS, "full_race": rejects})
        run = manager.wait(manager.submit("full_race", {}, 0)["run_id"])
        self.assertEqual(run["status"], "invalid")
        self.assertIn("time_step_s", run["error"])
        self.assertIsNone(run["result_sha256"])

    def test_invalid_model_outcome_and_exceptions_are_observable(self) -> None:
        def invalid(study, parameters, seed):
            return StudyResult("invalid", "invalid", "runtime numerical failure: x", {}, {},
                               [0.0], {}, error="runtime numerical failure: x")

        def raises(study, parameters, seed):
            raise RuntimeError("boom")

        manager = self.manager(executors={**EXECUTORS, "full_race": invalid, "digital_race": raises})
        bad = manager.wait(manager.submit("full_race", {}, 0)["run_id"])
        self.assertEqual(bad["status"], "invalid")
        self.assertIn("numerical failure", bad["error"])
        self.assertRegex(bad["result_sha256"], SHA)
        crashed = manager.wait(manager.submit("digital_race", {}, 0)["run_id"])
        self.assertEqual(crashed["status"], "failed")
        self.assertEqual(crashed["error"], "RuntimeError: boom")
        self.assertIsNone(crashed["result_sha256"])
        self.assertEqual(manager.telemetry(crashed["run_id"])["time_s"], [])

    def test_unmapped_study_fails_with_message(self) -> None:
        # Work 306 owner decision: inject an unmapped placeholder so this test
        # does not depend on whether the real corridor_lap study is mapped.
        def not_mapped(study, parameters, seed):
            raise StudyNotMappedError(
                f"study {study.study_id} has a parameter schema but no model mapping yet"
            )

        manager = self.manager(executors={**EXECUTORS, "corridor_lap": not_mapped})
        run = manager.wait(manager.submit("corridor_lap", {}, 0)["run_id"])
        self.assertEqual(run["status"], "failed")
        self.assertIn("no model mapping", run["error"])


class PersistenceTests(_TempDir):
    def test_new_manager_reloads_runs(self) -> None:
        first = self.manager()
        run = first.wait(first.submit("full_race", {}, 3)["run_id"])
        second = self.manager()
        reloaded = second.get(run["run_id"])
        self.assertEqual(reloaded, run)
        self.assertEqual(second.telemetry(run["run_id"]), first.telemetry(run["run_id"]))
        self.assertEqual([r["run_id"] for r in second.list()], [run["run_id"]])

    def test_interrupted_run_is_reported_failed_without_rewriting(self) -> None:
        path = self.data_dir / "runs" / "abc" / "run.json"
        path.parent.mkdir(parents=True)
        record = {"run_id": "abc", "study_id": "full_race", "status": "running",
                  "metrics": {}, "primary_metric": "race_time_s",
                  "created_at": "2026-11-28T00:00:00+00:00"}
        path.write_text(json.dumps(record), encoding="utf-8")
        manager = self.manager()
        shown = manager.get("abc")
        self.assertEqual(shown["status"], "failed")
        self.assertEqual(shown["error"], INTERRUPTED_ERROR)
        self.assertEqual(json.loads(path.read_text(encoding="utf-8"))["status"], "running")


@unittest.skipUnless(HAS_FASTAPI, "FastAPI and httpx are optional (pip install .[workbench])")
class RunEndpointTests(unittest.TestCase):
    def setUp(self) -> None:
        from fastapi.testclient import TestClient

        from formula_ultimate.workbench.app import create_app

        self.data_dir = Path(tempfile.mkdtemp(prefix="fu-workbench-runs-http-"))
        self.client = TestClient(create_app(self.data_dir))
        self.client.__enter__()

    def tearDown(self) -> None:
        self.client.__exit__(None, None, None)
        shutil.rmtree(self.data_dir, ignore_errors=True)

    def _wait(self, run_id: str) -> dict:
        return self.client.app.state.runs.wait(run_id)

    def test_post_get_list_and_telemetry(self) -> None:
        response = self.client.post("/api/runs", json={"study_id": "full_race", "parameters": {}, "seed": 0})
        self.assertEqual(response.status_code, 202, response.text)
        run_id = response.json()["run_id"]
        self._wait(run_id)
        run = self.client.get(f"/api/runs/{run_id}").json()
        self.assertEqual(run["status"], "completed")
        self.assertRegex(run["result_sha256"], SHA)
        self.assertIn(run_id, {r["run_id"] for r in self.client.get("/api/runs").json()})
        telemetry = self.client.get(f"/api/runs/{run_id}/telemetry").json()
        self.assertEqual(len(telemetry["channels"]["speed_mps"]["values"]), len(telemetry["time_s"]))

    def test_errors_name_the_field(self) -> None:
        cases = [
            ({"study_id": "full_race", "parameters": {"commanded_tractive_force_n": "fast"}},
             "commanded_tractive_force_n"),
            ({"study_id": "full_race", "parameters": {"no_such_parameter": 1.0}}, "no_such_parameter"),
            ({"study_id": "full_race", "parameters": {}, "seed": 1.5}, "seed"),
            ({"study_id": "full_race", "parameters": {}, "seed": True}, "seed"),
            ({"parameters": {}}, "study_id"),
        ]
        for body, field in cases:
            with self.subTest(body=body):
                response = self.client.post("/api/runs", json=body)
                self.assertEqual(response.status_code, 422, response.text)
                self.assertIn(field, response.json()["detail"])
        self.assertEqual(
            self.client.post("/api/runs", json={"study_id": "nope", "parameters": {}}).status_code, 404
        )
        self.assertEqual(self.client.get("/api/runs/missing").status_code, 404)
        self.assertEqual(self.client.get("/api/runs/missing/telemetry").status_code, 404)


if __name__ == "__main__":
    unittest.main()
