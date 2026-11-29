"""Gate 3: HTTP API contract of the Formula Ultimate Workbench (Work 300).

Protected acceptance suite. It tests public behaviour only; see
auto-loop-workbench/GOAL.md for the contract.
"""

from __future__ import annotations

import math
import os
import shutil
import tempfile
import time
import unittest
from pathlib import Path

TERMINAL = {"completed", "failed", "invalid"}
REQUIRED_STUDIES = {"full_race", "digital_race", "corridor_lap"}
POLL_TIMEOUT_S = 300.0


def _client(data_dir: Path):
    from fastapi.testclient import TestClient

    from formula_ultimate.workbench.app import create_app

    return TestClient(create_app(data_dir))


class WorkbenchContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.data_dir = Path(tempfile.mkdtemp(prefix="fu-workbench-acceptance-"))
        cls.client = _client(cls.data_dir)
        cls.client.__enter__()
        cls._studies = None

    @classmethod
    def tearDownClass(cls) -> None:
        cls.client.__exit__(None, None, None)
        shutil.rmtree(cls.data_dir, ignore_errors=True)

    # helpers -------------------------------------------------------------
    def studies(self) -> dict:
        if type(self)._studies is None:
            response = self.client.get("/api/studies")
            self.assertEqual(response.status_code, 200, response.text)
            type(self)._studies = {s["study_id"]: s for s in response.json()}
        return type(self)._studies

    def params(self, study_id: str) -> dict:
        return {p["name"]: p for p in self.studies()[study_id]["parameters"]}

    def wait(self, path: str) -> dict:
        deadline = time.monotonic() + POLL_TIMEOUT_S
        while True:
            response = self.client.get(path)
            self.assertEqual(response.status_code, 200, response.text)
            body = response.json()
            if body["status"] in TERMINAL:
                return body
            if time.monotonic() > deadline:
                self.fail(f"{path} did not finish within {POLL_TIMEOUT_S} s: {body['status']}")
            time.sleep(0.1)

    def start_run(self, study_id: str, parameters: dict | None = None, seed: int = 0) -> dict:
        response = self.client.post(
            "/api/runs", json={"study_id": study_id, "parameters": parameters or {}, "seed": seed}
        )
        self.assertIn(response.status_code, (201, 202), response.text)
        run_id = response.json()["run_id"]
        return self.wait(f"/api/runs/{run_id}")

    def run_default(self, study_id: str) -> dict:
        run = self.start_run(study_id)
        self.assertEqual(run["status"], "completed", run)
        return run

    # health and catalogue ------------------------------------------------
    def test_health(self) -> None:
        response = self.client.get("/api/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "ok")

    def test_study_schema(self) -> None:
        studies = self.studies()
        self.assertTrue(REQUIRED_STUDIES <= set(studies), set(studies))
        for study_id, study in studies.items():
            with self.subTest(study=study_id):
                self.assertIn("Level-0", study["claim_level"])
                self.assertTrue(study["title"].strip())
                metric_names = {m["name"] for m in study["metrics"]}
                self.assertIn(study["primary_metric"], metric_names)
                for metric in study["metrics"]:
                    self.assertIn(metric["direction"], ("minimize", "maximize"))
                    self.assertIsInstance(metric["unit"], str)
                self.assertGreater(len(study["parameters"]), 0)
                for p in study["parameters"]:
                    for key in ("name", "label", "unit", "group", "description"):
                        self.assertIsInstance(p[key], str, (p, key))
                    self.assertTrue(p["name"].strip() and p["label"].strip())
                    self.assertLessEqual(p["minimum"], p["default"], p)
                    self.assertLessEqual(p["default"], p["maximum"], p)
        full = self.params("full_race")
        self.assertIn("commanded_tractive_force_n", full)
        self.assertIn("initial_onboard_energy_j", full)
        self.assertEqual(self.client.get("/api/studies/full_race").status_code, 200)
        self.assertEqual(self.client.get("/api/studies/no_such_study").status_code, 404)

    def test_circuits(self) -> None:
        response = self.client.get("/api/circuits")
        self.assertEqual(response.status_code, 200)
        circuits = response.json()
        self.assertEqual(len(circuits), 10)
        for c in circuits:
            self.assertTrue(c["circuit_id"] and c["name"])
            self.assertGreater(c["lap_length_m"], 0)
            self.assertGreater(c["race_laps"], 0)

    def test_corridors(self) -> None:
        response = self.client.get("/api/corridors")
        self.assertEqual(response.status_code, 200)
        corridors = response.json()
        self.assertGreater(len(corridors), 0)
        for c in corridors:
            with self.subTest(corridor=c["corridor_id"]):
                points = c["points"]
                self.assertGreaterEqual(len(points), 50)
                for x, y in points:
                    self.assertTrue(math.isfinite(x) and math.isfinite(y))
                if c["closed_loop"]:
                    gap = math.dist(points[0], points[-1])
                    self.assertLessEqual(gap, 0.5)

    # runs ----------------------------------------------------------------
    def test_every_study_runs_with_defaults(self) -> None:
        for study_id in sorted(REQUIRED_STUDIES):
            with self.subTest(study=study_id):
                run = self.run_default(study_id)
                study = self.studies()[study_id]
                self.assertEqual(run["study_id"], study_id)
                self.assertIn("Level-0", run["claim_level"])
                self.assertRegex(run["result_sha256"], r"^[0-9a-f]{64}$")
                self.assertIn("seed", run["replay"])
                self.assertIn("model_version", run["replay"])
                self.assertTrue(str(run["outcome"]).strip())
                self.assertEqual(set(run["parameters"]), set(self.params(study_id)))
                metric = run["metrics"][study["primary_metric"]]
                self.assertTrue(metric is None or math.isfinite(metric))

    def test_telemetry(self) -> None:
        required = {"full_race": {"speed_mps", "remaining_energy_j"}, "corridor_lap": {"x_m", "y_m"}}
        for study_id, channels in required.items():
            with self.subTest(study=study_id):
                run = self.run_default(study_id)
                response = self.client.get(f"/api/runs/{run['run_id']}/telemetry")
                self.assertEqual(response.status_code, 200)
                body = response.json()
                t = body["time_s"]
                self.assertGreater(len(t), 1)
                self.assertLessEqual(len(t), 5000)
                self.assertTrue(all(b >= a for a, b in zip(t, t[1:])))
                self.assertTrue(channels <= set(body["channels"]), set(body["channels"]))
                for name, channel in body["channels"].items():
                    self.assertIsInstance(channel["unit"], str, name)
                    self.assertEqual(len(channel["values"]), len(t), name)

    def test_determinism_and_sensitivity(self) -> None:
        first = self.start_run("full_race", seed=7)
        second = self.start_run("full_race", seed=7)
        self.assertEqual(first["result_sha256"], second["result_sha256"])
        self.assertNotEqual(first["run_id"], second["run_id"])
        p = self.params("full_race")["commanded_tractive_force_n"]
        changed_value = p["default"] + 0.25 * (p["maximum"] - p["default"])
        if changed_value == p["default"]:
            changed_value = p["default"] - 0.25 * (p["default"] - p["minimum"])
        changed = self.start_run("full_race", {"commanded_tractive_force_n": changed_value}, seed=7)
        self.assertNotEqual(first["result_sha256"], changed["result_sha256"])
        self.assertEqual(changed["parameters"]["commanded_tractive_force_n"], changed_value)

    def test_input_validation(self) -> None:
        p = self.params("full_race")["commanded_tractive_force_n"]
        cases = [
            {"commanded_tractive_force_n": p["maximum"] * 10 + 1},
            {"commanded_tractive_force_n": "fast"},
            {"no_such_parameter": 1.0},
        ]
        for parameters in cases:
            with self.subTest(parameters=parameters):
                response = self.client.post(
                    "/api/runs", json={"study_id": "full_race", "parameters": parameters, "seed": 0}
                )
                self.assertEqual(response.status_code, 422, response.text)
                self.assertIn(next(iter(parameters)), response.text)
        response = self.client.post("/api/runs", json={"study_id": "nope", "parameters": {}, "seed": 0})
        self.assertEqual(response.status_code, 404)
        self.assertEqual(self.client.get("/api/runs/does-not-exist").status_code, 404)

    def test_run_list_and_persistence(self) -> None:
        run = self.run_default("full_race")
        listed = {r["run_id"] for r in self.client.get("/api/runs").json()}
        self.assertIn(run["run_id"], listed)
        with _client(self.data_dir) as fresh:
            response = fresh.get(f"/api/runs/{run['run_id']}")
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json()["result_sha256"], run["result_sha256"])

    def test_compare(self) -> None:
        p = self.params("full_race")["initial_onboard_energy_j"]
        a = self.run_default("full_race")
        b = self.start_run("full_race", {"initial_onboard_energy_j": (p["default"] + p["maximum"]) / 2})
        response = self.client.get(f"/api/compare?run_ids={a['run_id']},{b['run_id']}")
        self.assertEqual(response.status_code, 200, response.text)
        metrics = response.json()["metrics"]
        self.assertIn(self.studies()["full_race"]["primary_metric"], metrics)
        for name, m in metrics.items():
            self.assertEqual(len(m["values"]), 2, name)
            va, vb = m["values"]
            if va is not None and vb is not None:
                self.assertEqual(m["delta_from_first"][0], 0)
                self.assertAlmostEqual(m["delta_from_first"][1], vb - va, places=9)

    # setups --------------------------------------------------------------
    def test_setups(self) -> None:
        p = self.params("full_race")["commanded_tractive_force_n"]
        body = {"name": "Acceptance setup", "study_id": "full_race",
                "parameters": {"commanded_tractive_force_n": p["default"]}}
        response = self.client.post("/api/setups", json=body)
        self.assertEqual(response.status_code, 201, response.text)
        setup_id = response.json()["setup_id"]
        bad = dict(body, parameters={"commanded_tractive_force_n": p["maximum"] * 10 + 1})
        self.assertEqual(self.client.post("/api/setups", json=bad).status_code, 422)
        with _client(self.data_dir) as fresh:
            ids = {s["setup_id"] for s in fresh.get("/api/setups").json()}
            self.assertIn(setup_id, ids)

    # sweeps --------------------------------------------------------------
    def test_sweeps(self) -> None:
        params = self.params("full_race")
        f = params["commanded_tractive_force_n"]
        e = params["initial_onboard_energy_j"]
        f_values = [f["default"], (f["default"] + f["maximum"]) / 2, f["maximum"]]
        e_values = [e["default"], (e["default"] + e["maximum"]) / 2]
        for axes, expected in (
            ([{"name": "commanded_tractive_force_n", "values": f_values}], 3),
            ([{"name": "commanded_tractive_force_n", "values": f_values[:2]},
              {"name": "initial_onboard_energy_j", "values": e_values}], 4),
        ):
            with self.subTest(points=expected):
                response = self.client.post("/api/sweeps", json={
                    "study_id": "full_race", "base_parameters": {}, "axes": axes, "seed": 0})
                self.assertIn(response.status_code, (201, 202), response.text)
                sweep = self.wait(f"/api/sweeps/{response.json()['sweep_id']}")
                self.assertEqual(sweep["status"], "completed", sweep)
                self.assertEqual(sweep["metric"], self.studies()["full_race"]["primary_metric"])
                self.assertEqual(len(sweep["points"]), expected)
                seen = set()
                for point in sweep["points"]:
                    key = tuple(point["parameters"][a["name"]] for a in axes)
                    seen.add(key)
                    self.assertIn(point["status"], TERMINAL)
                    self.assertTrue(point["run_id"])
                self.assertEqual(len(seen), expected)
        bad = {"study_id": "full_race", "base_parameters": {}, "seed": 0,
               "axes": [{"name": "commanded_tractive_force_n", "values": [f["maximum"] * 10 + 1]}]}
        self.assertEqual(self.client.post("/api/sweeps", json=bad).status_code, 422)
        big = {"study_id": "full_race", "base_parameters": {}, "seed": 0, "axes": [
            {"name": "commanded_tractive_force_n", "values": [f["default"]] * 21},
            {"name": "initial_onboard_energy_j", "values": [e["default"]] * 20}]}
        self.assertEqual(self.client.post("/api/sweeps", json=big).status_code, 422)

    # optimizer -----------------------------------------------------------
    def _optimize(self, body: dict) -> dict:
        response = self.client.post("/api/optimizations", json=body)
        self.assertIn(response.status_code, (201, 202), response.text)
        result = self.wait(f"/api/optimizations/{response.json()['optimization_id']}")
        self.assertEqual(result["status"], "completed", result)
        return result

    def test_optimizer(self) -> None:
        study = self.studies()["full_race"]
        f = self.params("full_race")["commanded_tractive_force_n"]
        low = f["minimum"] + 0.1 * (f["maximum"] - f["minimum"])
        high = f["maximum"]
        body = {"study_id": "full_race", "base_parameters": {}, "budget": 10, "seed": 3,
                "variables": [{"name": "commanded_tractive_force_n", "minimum": low, "maximum": high}]}
        result = self._optimize(body)
        self.assertEqual(result["metric"], study["primary_metric"])
        direction = result["direction"]
        self.assertIn(direction, ("minimize", "maximize"))
        self.assertLessEqual(len(result["evaluations"]), 10)
        self.assertGreater(len(result["evaluations"]), 1)
        for ev in result["evaluations"]:
            value = ev["parameters"]["commanded_tractive_force_n"]
            self.assertGreaterEqual(value, low)
            self.assertLessEqual(value, high)
        best = result["best"]["metric_value"]
        baseline = result["baseline"]["metric_value"]
        if baseline is not None:
            self.assertIsNotNone(best)
            if direction == "minimize":
                self.assertLessEqual(best, baseline)
            else:
                self.assertGreaterEqual(best, baseline)
        again = self._optimize(body)
        self.assertEqual(again["best"]["parameters"], result["best"]["parameters"])
        outside = dict(body, variables=[{"name": "commanded_tractive_force_n",
                                         "minimum": f["minimum"], "maximum": f["maximum"] * 10 + 1}])
        self.assertEqual(self.client.post("/api/optimizations", json=outside).status_code, 422)

    # assistant -----------------------------------------------------------
    def test_assistant(self) -> None:
        run = self.run_default("full_race")
        # Work 327: with any-vendor auto-selection, every vendor key must be cleared
        # before the "no provider available" check.
        keys = ("FU_ASSISTANT_PROVIDER", "ANTHROPIC_API_KEY", "OPENAI_API_KEY", "GEMINI_API_KEY",
                "GOOGLE_API_KEY", "FU_ASSISTANT_API_KEY", "FU_ASSISTANT_BASE_URL")
        saved = {k: os.environ.get(k) for k in keys}
        try:
            os.environ["FU_ASSISTANT_PROVIDER"] = "fake"
            response = self.client.post("/api/assistant/explain", json={"run_id": run["run_id"]})
            self.assertEqual(response.status_code, 200, response.text)
            body = response.json()
            self.assertEqual(body["provider"], "fake")
            self.assertTrue(body["text"].strip())
            self.assertRegex(body["evidence_note"].lower(), r"untested|not (yet )?(been )?(tested|run)")
            params = self.params("full_race")
            for s in body["suggestions"]:
                p = params[s["parameter"]]
                self.assertGreaterEqual(s["value"], p["minimum"])
                self.assertLessEqual(s["value"], p["maximum"])
                self.assertTrue(s["rationale"].strip())
            missing = self.client.post("/api/assistant/explain", json={"run_id": "does-not-exist"})
            self.assertEqual(missing.status_code, 404)
            for k in keys:
                os.environ.pop(k, None)
            unavailable = self.client.post("/api/assistant/explain", json={"run_id": run["run_id"]})
            self.assertEqual(unavailable.status_code, 503)
            self.assertIn("ANTHROPIC_API_KEY", unavailable.text)
        finally:
            for k, v in saved.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v


if __name__ == "__main__":
    unittest.main()
