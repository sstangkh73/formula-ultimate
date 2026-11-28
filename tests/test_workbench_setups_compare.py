"""Workbench setups and run comparison (Work 308).

Store and comparison tests need only the standard library and numpy. HTTP
tests skip when FastAPI is absent, because CI installs only numpy.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path
import shutil
import tempfile
import unittest

from formula_ultimate.workbench.compare import CompareError, compare_runs
from formula_ultimate.workbench.setups import SetupStore, SetupValidationError
from formula_ultimate.workbench.studies import ParameterValidationError, get_study

HAS_FASTAPI = all(importlib.util.find_spec(name) is not None for name in ("fastapi", "httpx"))


class StoreTests(unittest.TestCase):
    def setUp(self) -> None:
        self.data_dir = Path(tempfile.mkdtemp(prefix="fu-workbench-setups-"))

    def tearDown(self) -> None:
        shutil.rmtree(self.data_dir, ignore_errors=True)

    def test_create_get_list_reload_and_skip_bad_file(self) -> None:
        store = SetupStore(self.data_dir)
        setup = store.create("  baseline  ", "full_race", {"time_step_s": 0.5})
        self.assertEqual(setup["name"], "baseline")
        self.assertEqual(setup["parameters"]["mass_kg"], get_study("full_race").parameter("mass_kg").default)
        self.assertEqual(store.get(setup["setup_id"]), setup)
        (self.data_dir / "setups" / "bad.json").write_text("not json", encoding="utf-8")
        self.assertEqual(SetupStore(self.data_dir).list(), [setup])

    def test_validation_writes_nothing(self) -> None:
        store = SetupStore(self.data_dir)
        for name in ("", "   ", 3, "x" * 201):
            with self.subTest(name=name), self.assertRaises(SetupValidationError):
                store.create(name, "full_race", {})
        with self.assertRaises(ParameterValidationError) as ctx:
            store.create("bad", "full_race", {"commanded_tractive_force_n": 1.0e99})
        self.assertIn("commanded_tractive_force_n", str(ctx.exception))
        with self.assertRaises(KeyError):
            store.create("bad", "missing", {})
        self.assertEqual(list((self.data_dir / "setups").glob("*.json")), [])


class CompareTests(unittest.TestCase):
    def record(self, run_id: str, study_id: str = "full_race") -> dict:
        study = get_study(study_id)
        return {
            "run_id": run_id,
            "study_id": study_id,
            "status": "completed",
            "outcome": "finished",
            "metrics": {metric.name: 1.0 for metric in study.metrics},
            "parameters": study.defaults(),
        }

    def test_deltas_none_nonfinite_and_parameters(self) -> None:
        first = self.record("a")
        second = self.record("b")
        first["metrics"]["race_time_s"] = None
        second["metrics"]["race_time_s"] = 4.0
        first["metrics"]["distance_m"] = float("nan")
        second["metrics"]["distance_m"] = float("inf")
        first["metrics"]["final_speed_mps"] = True
        second["metrics"]["final_speed_mps"] = 3.0
        second["parameters"]["mass_kg"] += 2.0
        first["metrics"]["consumed_energy_j"] = 2.0
        second["metrics"]["consumed_energy_j"] = None
        result = compare_runs([first, second])
        self.assertEqual(result["metrics"]["consumed_energy_j"]["delta_from_first"], [0.0, None])
        self.assertEqual(result["metrics"]["remaining_energy_j"]["delta_from_first"], [0.0, 0.0])
        self.assertEqual(result["metrics"]["race_time_s"]["values"], [None, 4.0])
        self.assertEqual(result["metrics"]["race_time_s"]["delta_from_first"], [None, None])
        self.assertEqual(result["metrics"]["distance_m"]["values"], [None, None])
        self.assertEqual(result["metrics"]["final_speed_mps"]["values"], [None, 3.0])
        self.assertEqual(result["parameters"]["mass_kg"]["delta_from_first"], [0.0, 2.0])

    def test_errors(self) -> None:
        record = self.record("a")
        with self.assertRaises(CompareError):
            compare_runs([record])
        with self.assertRaises(CompareError):
            compare_runs([self.record(str(i)) for i in range(11)])
        with self.assertRaises(CompareError):
            compare_runs([record, self.record("b", "digital_race")])


@unittest.skipUnless(HAS_FASTAPI, "FastAPI is not installed")
class HttpTests(unittest.TestCase):
    def setUp(self) -> None:
        from fastapi.testclient import TestClient
        from formula_ultimate.workbench.app import create_app

        self.data_dir = Path(tempfile.mkdtemp(prefix="fu-workbench-setups-http-"))
        self.client = TestClient(create_app(self.data_dir))
        self.client.__enter__()

    def tearDown(self) -> None:
        self.client.__exit__(None, None, None)
        shutil.rmtree(self.data_dir, ignore_errors=True)

    def test_setup_endpoints_and_persistence(self) -> None:
        response = self.client.post("/api/setups", json={"name": "base", "study_id": "full_race", "parameters": {}})
        self.assertEqual(response.status_code, 201, response.text)
        setup_id = response.json()["setup_id"]
        self.assertEqual(self.client.get(f"/api/setups/{setup_id}").status_code, 200)
        self.assertEqual(self.client.get("/api/setups/missing").status_code, 404)
        bad = self.client.post("/api/setups", json={"name": "bad", "study_id": "full_race", "parameters": {"mass_kg": 1e9}})
        self.assertEqual(bad.status_code, 422)
        self.assertIn("mass_kg", bad.json()["detail"])
        self.assertEqual(self.client.post("/api/setups", json={"name": "bad", "study_id": "missing", "parameters": {}}).status_code, 404)
        self.client.__exit__(None, None, None)
        from fastapi.testclient import TestClient
        from formula_ultimate.workbench.app import create_app
        self.client = TestClient(create_app(self.data_dir))
        self.client.__enter__()
        self.assertEqual(len(self.client.get("/api/setups").json()), 1)

    def test_compare_endpoint(self) -> None:
        first = self.client.post("/api/runs", json={"study_id": "full_race", "parameters": {}}).json()
        study = self.client.get("/api/studies/full_race").json()
        parameter = next(item for item in study["parameters"] if item["name"] == "initial_onboard_energy_j")
        midpoint = (parameter["default"] + parameter["maximum"]) / 2
        second = self.client.post("/api/runs", json={"study_id": "full_race", "parameters": {"initial_onboard_energy_j": midpoint}}).json()
        self.client.app.state.runs.wait(first["run_id"], timeout_s=120)
        self.client.app.state.runs.wait(second["run_id"], timeout_s=120)
        response = self.client.get(f"/api/compare?run_ids={first['run_id']},{second['run_id']}")
        self.assertEqual(response.status_code, 200, response.text)
        result = response.json()
        compared = 0
        for metric in result["metrics"].values():
            if metric["values"][0] is not None and metric["values"][1] is not None:
                compared += 1
                self.assertEqual(metric["delta_from_first"][1], metric["values"][1] - metric["values"][0])
        self.assertGreater(compared, 0)
        self.assertEqual(result["parameters"]["initial_onboard_energy_j"]["values"][1], midpoint)
        other = self.client.post("/api/runs", json={"study_id": "digital_race", "parameters": {}}).json()
        mixed = self.client.get(f"/api/compare?run_ids={first['run_id']},{other['run_id']}")
        self.assertEqual(mixed.status_code, 422)
        self.assertIn("different studies", mixed.json()["detail"])
        self.client.app.state.runs.wait(other["run_id"], timeout_s=120)
        self.assertEqual(self.client.get("/api/compare").status_code, 422)
        self.assertEqual(self.client.get(f"/api/compare?run_ids={first['run_id']}").status_code, 422)
        self.assertEqual(self.client.get("/api/compare?run_ids=missing,also-missing").status_code, 404)


if __name__ == "__main__":
    unittest.main()
