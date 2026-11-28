"""Workbench seeded optimizer (Work 310)."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import shutil
import tempfile
import time
import unittest

from formula_ultimate.workbench.executors import EXECUTORS, StudyResult
from formula_ultimate.workbench.optimizer import (
    INTERRUPTED_OPTIMIZATION_ERROR,
    OptimizationManager,
    OptimizationValidationError,
    _score,
)
from formula_ultimate.workbench.runs import RunManager
from formula_ultimate.workbench.studies import ParameterValidationError, get_study


HAS_FASTAPI = all(importlib.util.find_spec(name) is not None for name in ("fastapi", "httpx"))


class OptimizationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.data_dir = Path(tempfile.mkdtemp(prefix="fu-workbench-optimizer-"))
        self.runs = RunManager(self.data_dir, executors={**EXECUTORS, "full_race": self.fake})
        self.optimizations = OptimizationManager(self.data_dir, self.runs)

    def tearDown(self) -> None:
        self.optimizations.shutdown()
        self.runs.shutdown()
        shutil.rmtree(self.data_dir, ignore_errors=True)

    @staticmethod
    def fake(study, parameters, seed):
        force = parameters["commanded_tractive_force_n"]
        race_time_s = 100.0 + ((force - 7000.0) / 1000.0) ** 2
        return StudyResult("completed", "finished", "", {"race_time_s": race_time_s}, {"seed": seed}, [0.0], {})

    @staticmethod
    def failing(study, parameters, seed):
        raise RuntimeError("boom")

    def create(self, **kwargs):
        return self.optimizations.create(
            "full_race", {},
            [{"name": "commanded_tractive_force_n", "minimum": 1200, "maximum": 12000}],
            kwargs.pop("budget", 10), kwargs.pop("seed", 3),
        )

    def wait_for(self, record):
        return self.optimizations.wait(record["optimization_id"], 30)

    def test_budget_bounds_and_baseline(self):
        result = self.wait_for(self.create())
        self.assertEqual(result["status"], "completed")
        self.assertTrue(1 < len(result["evaluations"]) <= 10)
        self.assertEqual(result["evaluations"][0]["phase"], "baseline")
        self.assertEqual(result["evaluations"][0]["parameters"]["commanded_tractive_force_n"], 4500.0)
        self.assertTrue(all(1200 <= e["parameters"]["commanded_tractive_force_n"] <= 12000 for e in result["evaluations"]))
        for evaluation in result["evaluations"]:
            run = self.runs.get(evaluation["run_id"])
            self.assertEqual(run["metrics"]["race_time_s"], evaluation["metric_value"])

    def test_best_not_worse_and_improves(self):
        result = self.wait_for(self.create(budget=20))
        self.assertLessEqual(result["best"]["metric_value"], result["baseline"]["metric_value"])
        self.assertLess(abs(result["best"]["parameters"]["commanded_tractive_force_n"] - 7000), 2500)

    def test_same_request_same_result_and_seed_matters(self):
        first = self.wait_for(self.create(seed=4))
        second = self.wait_for(self.create(seed=4))
        third = self.wait_for(self.create(seed=5))
        self.assertEqual([e["parameters"] for e in first["evaluations"]], [e["parameters"] for e in second["evaluations"]])
        self.assertEqual(first["best"]["parameters"], second["best"]["parameters"])
        self.assertNotEqual([e["parameters"] for e in first["evaluations"]], [e["parameters"] for e in third["evaluations"]])

    def test_maximize_direction(self):
        self.assertLess(_score(3, "completed", "maximize"), _score(2, "completed", "maximize"))
        self.assertEqual(_score(float("nan"), "completed", "maximize"), float("inf"))
        self.assertEqual(_score(True, "completed", "maximize"), float("inf"))
        self.assertEqual(_score(99, "failed", "maximize"), float("inf"))

    def test_validation_rejects_without_queueing_runs(self):
        cases = [
            ({"minimum": 12001, "maximum": 12002}, ParameterValidationError),
            ({"minimum": -1, "maximum": 1}, ParameterValidationError),
            ({"minimum": 2, "maximum": 2}, ParameterValidationError),
            ({"minimum": "x", "maximum": 2}, ParameterValidationError),
            ({"minimum": True, "maximum": 2}, ParameterValidationError),
        ]
        for bounds, error in cases:
            with self.subTest(bounds=bounds), self.assertRaises(error) as caught:
                self.optimizations.create("full_race", {}, [{"name": "commanded_tractive_force_n", **bounds}], 4, 0)
            self.assertIn("commanded_tractive_force_n", str(caught.exception))
        with self.assertRaises(ParameterValidationError) as caught:
            self.optimizations.create("full_race", {}, [{"name": "missing", "minimum": 1, "maximum": 2}], 4, 0)
        self.assertIn("missing", str(caught.exception))
        with self.assertRaises(OptimizationValidationError):
            self.optimizations.create("full_race", {}, [{"name": "mass_kg", "minimum": 300, "maximum": 400}] * 2, 4, 0)
        with self.assertRaises(OptimizationValidationError):
            self.optimizations.create("full_race", {}, [], 4, 0)
        with self.assertRaises(OptimizationValidationError):
            self.optimizations.create("full_race", {}, [{"name": "mass_kg", "minimum": 300, "maximum": 400}] * 9, 4, 0)
        for bad_budget in (1, 201, True):
            with self.assertRaises(OptimizationValidationError):
                self.optimizations.create("full_race", {}, [{"name": "mass_kg", "minimum": 300, "maximum": 400}], bad_budget, 0)
        with self.assertRaises(OptimizationValidationError):
            self.optimizations.create("full_race", {}, [{"name": "mass_kg", "minimum": 300, "maximum": 400}], 4, "x")
        with self.assertRaises(ParameterValidationError) as caught:
            self.optimizations.create("full_race", {"mass_kg": "x"}, [{"name": "mass_kg", "minimum": 300, "maximum": 400}], 4, 0)
        self.assertIn("mass_kg", str(caught.exception))
        self.assertEqual(self.runs.list(), [])
        self.assertEqual(self.optimizations.list(), [])

    def test_projected_baseline(self):
        result = self.wait_for(self.optimizations.create("full_race", {"commanded_tractive_force_n": 4500}, [{"name": "commanded_tractive_force_n", "minimum": 6000, "maximum": 8000}], 4, 0))
        self.assertEqual(result["projected_variables"], ["commanded_tractive_force_n"])
        self.assertEqual(result["baseline"]["parameters"]["commanded_tractive_force_n"], 6000.0)
        self.assertEqual(result["base_parameters"]["commanded_tractive_force_n"], 4500.0)
        run = self.runs.get(result["baseline"]["run_id"])
        self.assertEqual(run["parameters"]["commanded_tractive_force_n"], 6000.0)
        self.assertTrue(all(6000 <= e["parameters"]["commanded_tractive_force_n"] <= 8000 for e in result["evaluations"]))

    def test_failed_runs_stay_visible(self):
        self.optimizations.shutdown()
        self.runs.shutdown()
        self.runs = RunManager(self.data_dir, executors={**EXECUTORS, "full_race": self.failing})
        self.optimizations = OptimizationManager(self.data_dir, self.runs)
        result = self.wait_for(self.create(budget=4))
        self.assertEqual(result["status"], "completed")
        self.assertTrue(all(e["status"] == "failed" and e["metric_value"] is None and e["error"] for e in result["evaluations"]))
        self.assertEqual(result["best"]["index"], 0)

    def test_persistence_and_interrupted_reload(self):
        result = self.wait_for(self.create(budget=4))
        self.optimizations.shutdown()
        reloaded = OptimizationManager(self.data_dir, self.runs)
        self.assertEqual(reloaded.get(result["optimization_id"])["evaluations"], result["evaluations"])
        interrupted = {**result, "optimization_id": "interrupted", "status": "running"}
        (self.data_dir / "optimizations" / "interrupted.json").write_text(json.dumps(interrupted), encoding="utf-8")
        (self.data_dir / "optimizations" / "bad.json").write_text("not json", encoding="utf-8")
        reloaded.shutdown()
        final = OptimizationManager(self.data_dir, self.runs)
        self.assertEqual(final.get("interrupted")["status"], "failed")
        self.assertEqual(final.get("interrupted")["error"], INTERRUPTED_OPTIMIZATION_ERROR)
        self.assertEqual({item["optimization_id"] for item in final.list()}, {result["optimization_id"], "interrupted"})
        final.shutdown()

    def test_unknown_study_and_unknown_id(self):
        with self.assertRaises(KeyError):
            self.optimizations.create("nope", {}, [], 4, 0)
        with self.assertRaises(KeyError):
            self.optimizations.get("missing")


@unittest.skipUnless(HAS_FASTAPI, "FastAPI is not installed")
class OptimizationHttpTests(unittest.TestCase):
    def test_http_contract(self):
        from fastapi.testclient import TestClient
        from formula_ultimate.workbench.app import create_app
        data_dir = Path(tempfile.mkdtemp(prefix="fu-workbench-optimizer-http-"))
        try:
            with TestClient(create_app(data_dir)) as client:
                response = client.post("/api/optimizations", json={"study_id": "full_race", "base_parameters": {}, "variables": [{"name": "commanded_tractive_force_n", "minimum": 1200, "maximum": 12000}], "budget": 4})
                self.assertEqual(response.status_code, 202, response.text)
                optimization_id = response.json()["optimization_id"]
                deadline = time.monotonic() + 120
                while time.monotonic() < deadline:
                    body = client.get(f"/api/optimizations/{optimization_id}").json()
                    if body["status"] in {"completed", "failed", "invalid"}:
                        break
                    time.sleep(0.05)
                self.assertEqual(body["status"], "completed")
                self.assertLessEqual(len(body["evaluations"]), 4)
                self.assertEqual(body["metric"], "race_time_s")
                self.assertEqual(body["direction"], "minimize")
                self.assertIn("Level-0", body["claim_level"])
                outside = client.post("/api/optimizations", json={"study_id": "full_race", "variables": [{"name": "commanded_tractive_force_n", "minimum": 0, "maximum": 120001}], "budget": 4})
                self.assertEqual(outside.status_code, 422)
                self.assertIn("commanded_tractive_force_n", outside.text)
                self.assertEqual(client.post("/api/optimizations", json={"study_id": "full_race", "variables": [{"name": "commanded_tractive_force_n", "minimum": 0, "maximum": 1}], "budget": 1}).status_code, 422)
                self.assertIn(optimization_id, {item["optimization_id"] for item in client.get("/api/optimizations").json()})
                self.assertEqual(client.get("/api/optimizations/missing").status_code, 404)
                self.assertEqual(client.post("/api/optimizations", json={"study_id": "nope", "variables": [], "budget": 4}).status_code, 404)
                self.assertEqual(client.post("/api/optimizations", json={"study_id": 5}).status_code, 422)
        finally:
            shutil.rmtree(data_dir, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
