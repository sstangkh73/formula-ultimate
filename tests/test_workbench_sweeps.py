"""Workbench parameter sweeps (Work 309)."""

from __future__ import annotations

import importlib.util
import shutil
from pathlib import Path
import tempfile
import time
import unittest

import numpy

from formula_ultimate.workbench.executors import EXECUTORS, StudyResult
from formula_ultimate.workbench.runs import RunManager
from formula_ultimate.workbench.studies import ParameterValidationError, get_study
from formula_ultimate.workbench.sweeps import SweepManager, SweepValidationError


HAS_FASTAPI = all(importlib.util.find_spec(n) is not None for n in ("fastapi", "httpx"))


class SweepTests(unittest.TestCase):
    def setUp(self) -> None:
        self.data_dir = Path(tempfile.mkdtemp(prefix="fu-workbench-sweeps-"))
        self.runs = RunManager(self.data_dir, executors={**EXECUTORS, "full_race": self.fake})
        self.sweeps = SweepManager(self.data_dir, self.runs)

    def tearDown(self) -> None:
        self.runs.shutdown()
        shutil.rmtree(self.data_dir, ignore_errors=True)

    @staticmethod
    def fake(study, parameters, seed):
        return StudyResult("completed", "finished", "", {"race_time_s": parameters["commanded_tractive_force_n"] / 1000.0}, {"seed": seed}, [0.0], {},)

    @staticmethod
    def failing(study, parameters, seed):
        raise RuntimeError("boom")

    def wait_for_points(self, sweep) -> dict:
        for point in sweep["points"]:
            self.runs.wait(point["run_id"])
        return self.sweeps.get(sweep["sweep_id"])

    def test_one_and_two_dimensional_grid_and_best(self) -> None:
        sweep = self.sweeps.create("full_race", {}, [{"name": "commanded_tractive_force_n", "values": [3000, 4000, 5000]}], 2)
        shown = self.wait_for_points(sweep)
        self.assertEqual([p["parameters"]["commanded_tractive_force_n"] for p in shown["points"]], [3000.0, 4000.0, 5000.0])
        self.assertTrue(all(p["status"] == "completed" for p in shown["points"]))
        self.assertEqual([p["metric_value"] for p in shown["points"]], [3.0, 4.0, 5.0])
        self.assertEqual(shown["status"], "completed")
        self.assertEqual(shown["best"]["index"], 0)
        self.assertEqual(shown["best"]["run_id"], shown["points"][0]["run_id"])
        self.assertEqual(shown["best"]["metric_value"], 3.0)

        two = self.sweeps.create("full_race", {}, [{"name": "commanded_tractive_force_n", "values": [3000, 4000]}, {"name": "mass_kg", "values": [700, 800]}], 2)
        two_shown = self.wait_for_points(two)
        self.assertEqual(two_shown["status"], "completed")
        self.assertTrue(all(p["metric_value"] == p["parameters"]["commanded_tractive_force_n"] / 1000.0 for p in two_shown["points"]))
        pairs = [(p["parameters"]["commanded_tractive_force_n"], p["parameters"]["mass_kg"]) for p in two_shown["points"]]
        self.assertEqual(pairs, [(3000.0, 700.0), (3000.0, 800.0), (4000.0, 700.0), (4000.0, 800.0)])

    def test_validation_queues_nothing(self) -> None:
        cases = [
            ([{"name": "commanded_tractive_force_n", "values": [1e9]}], ParameterValidationError),
            ([{"name": "commanded_tractive_force_n", "values": ["fast"]}], ParameterValidationError),
            ([{"name": "no_such", "values": [1]}], ParameterValidationError),
            ([], SweepValidationError), (None, SweepValidationError),
            ([{"name": "mass_kg", "values": []}], SweepValidationError),
            ([{"name": "mass_kg", "values": [700]}, {"name": "mass_kg", "values": [800]}], SweepValidationError),
            ([{"name": "mass_kg", "values": [700, 700]}], SweepValidationError),
            ([{"name": "mass_kg", "values": [700]}, {"name": "drag_area_m2", "values": [1]}, {"name": "waste_heat_power_w", "values": [1]}], SweepValidationError),
        ]
        for axes, error in cases:
            with self.subTest(axes=axes), self.assertRaises(error):
                self.sweeps.create("full_race", {}, axes, 0)
        with self.assertRaises(ParameterValidationError) as context:
            self.sweeps.create("full_race", {"commanded_tractive_force_n": 1e9}, [{"name": "mass_kg", "values": [700]}], 0)
        self.assertIn("commanded_tractive_force_n", str(context.exception))
        with self.assertRaises(SweepValidationError):
            self.sweeps.create("full_race", {"mass_kg": 700}, [{"name": "mass_kg", "values": list(range(21))}, {"name": "drag_area_m2", "values": list(range(20))}], 0)
        with self.assertRaises(SweepValidationError):
            self.sweeps.create("full_race", {}, [{"name": "mass_kg", "values": [700]}], True)
        with self.assertRaises(KeyError):
            self.sweeps.create("missing", {}, [{"name": "mass_kg", "values": [700]}], 0)
        self.assertEqual(self.runs.list(), [])
        self.assertEqual(list((self.data_dir / "sweeps").glob("*.json")), [])

    def test_exactly_400_points_is_accepted(self) -> None:
        study = get_study("full_race")
        force, mass = study.parameter("commanded_tractive_force_n"), study.parameter("mass_kg")
        forces = [float(value) for value in numpy.linspace(force.minimum, force.maximum, 20)]
        masses = [float(value) for value in numpy.linspace(mass.minimum, mass.maximum, 20)]
        sweep = self.sweeps.create("full_race", {}, [{"name": force.name, "values": forces}, {"name": mass.name, "values": masses}], 0)
        shown = self.wait_for_points(sweep)
        self.assertEqual(shown["status"], "completed")
        self.assertEqual(shown["point_count"], 400)
        self.assertEqual(len({(p["parameters"][force.name], p["parameters"][mass.name]) for p in shown["points"]}), 400)

    def test_failing_executor_marks_every_point_failed(self) -> None:
        data_dir = Path(tempfile.mkdtemp(prefix="fu-workbench-sweeps-failing-"))
        runs = RunManager(data_dir, executors={**EXECUTORS, "full_race": self.failing})
        try:
            sweeps = SweepManager(data_dir, runs)
            sweep = sweeps.create("full_race", {}, [{"name": "mass_kg", "values": [700, 800]}], 0)
            for point in sweep["points"]:
                runs.wait(point["run_id"])
            shown = sweeps.get(sweep["sweep_id"])
            self.assertTrue(all(p["status"] == "failed" and p["metric_value"] is None for p in shown["points"]))
            self.assertEqual(shown["status"], "completed")
            self.assertIsNone(shown["best"])
            self.assertEqual(shown["counts"], {"failed": 2})
        finally:
            runs.shutdown()
            shutil.rmtree(data_dir, ignore_errors=True)

    def test_reload_and_missing_run(self) -> None:
        sweep = self.sweeps.create("full_race", {}, [{"name": "mass_kg", "values": [700]}], 0)
        run_id = sweep["points"][0]["run_id"]
        self.runs.wait(run_id)
        self.runs.shutdown()
        self.runs = RunManager(self.data_dir, executors={**EXECUTORS, "full_race": self.fake})
        reloaded = SweepManager(self.data_dir, self.runs)
        self.assertEqual(reloaded.get(sweep["sweep_id"])["point_count"], 1)
        (self.data_dir / "sweeps" / "bad.json").write_text("not json", encoding="utf-8")
        self.assertEqual(len(SweepManager(self.data_dir, self.runs).list()), 1)
        (self.data_dir / "runs" / run_id / "run.json").unlink()
        missing_runs = RunManager(self.data_dir, executors={**EXECUTORS, "full_race": self.fake})
        try:
            missing = SweepManager(self.data_dir, missing_runs).get(sweep["sweep_id"])
            self.assertEqual(missing["points"][0]["error"], "run record not found")
        finally:
            missing_runs.shutdown()


@unittest.skipUnless(HAS_FASTAPI, "FastAPI is not installed")
class SweepHttpTests(unittest.TestCase):
    def setUp(self) -> None:
        from fastapi.testclient import TestClient
        from formula_ultimate.workbench.app import create_app
        self.data_dir = Path(tempfile.mkdtemp(prefix="fu-workbench-sweeps-http-"))
        self.client = TestClient(create_app(self.data_dir))
        self.client.__enter__()

    def tearDown(self) -> None:
        self.client.__exit__(None, None, None)
        shutil.rmtree(self.data_dir, ignore_errors=True)

    def poll(self, path: str) -> dict:
        deadline = time.monotonic() + 120.0
        while time.monotonic() < deadline:
            body = self.client.get(path).json()
            if body["status"] in {"completed", "failed", "invalid"}:
                return body
            time.sleep(0.05)
        self.fail(f"timed out waiting for {path}: {body}")

    def test_sweep_and_validation_over_http(self) -> None:
        study = get_study("full_race")
        force, energy = study.parameter("commanded_tractive_force_n"), study.parameter("initial_onboard_energy_j")
        values = [force.default, (force.default + force.maximum) / 2.0]
        response = self.client.post("/api/sweeps", json={"study_id": "full_race", "base_parameters": {}, "axes": [{"name": force.name, "values": values}], "seed": 0})
        self.assertEqual(response.status_code, 202, response.text)
        sweep_id = response.json()["sweep_id"]
        sweep = self.poll(f"/api/sweeps/{sweep_id}")
        self.assertEqual(sweep["metric"], study.primary_metric)
        self.assertEqual(len(sweep["points"]), 2)
        first = sweep["points"][0]
        run = self.client.get(f"/api/runs/{first['run_id']}").json()
        self.assertEqual(first["metric_value"], run["metrics"][study.primary_metric])
        separate = self.client.post("/api/runs", json={"study_id": "full_race", "parameters": first["parameters"], "seed": 0})
        self.assertEqual(separate.status_code, 202, separate.text)
        separate_run = self.poll(f"/api/runs/{separate.json()['run_id']}")
        self.assertEqual(separate_run["result_sha256"], first["result_sha256"])
        self.assertIn(sweep_id, {item["sweep_id"] for item in self.client.get("/api/sweeps").json()})
        bad = self.client.post("/api/sweeps", json={"study_id": "full_race", "base_parameters": {}, "axes": [{"name": force.name, "values": [force.maximum * 10 + 1]}], "seed": 0})
        self.assertEqual(bad.status_code, 422)
        self.assertIn(force.name, bad.json()["detail"])
        too_many = self.client.post("/api/sweeps", json={"study_id": "full_race", "base_parameters": {}, "axes": [{"name": force.name, "values": [force.default] * 21}, {"name": energy.name, "values": [energy.default] * 20}], "seed": 0})
        self.assertEqual(too_many.status_code, 422)
        self.assertEqual(self.client.post("/api/sweeps", json={"study_id": "missing", "base_parameters": {}, "axes": [{"name": force.name, "values": values}]}).status_code, 404)
        self.assertEqual(self.client.get("/api/sweeps/nope").status_code, 404)
        self.assertEqual(self.client.post("/api/sweeps", json={"study_id": 5, "base_parameters": {}, "axes": []}).status_code, 422)


if __name__ == "__main__":
    unittest.main()
