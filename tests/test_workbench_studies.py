"""Workbench study registry, parameter schema and full_race mapping (Work 303).

The registry tests need only the standard library and numpy. The HTTP tests
skip when FastAPI is absent, because CI installs only numpy.
"""

from __future__ import annotations

import importlib.util
import math
import shutil
import tempfile
import unittest
from pathlib import Path

from formula_ultimate.workbench.studies import (
    ParameterValidationError,
    STUDIES,
    full_race_inputs,
    get_study,
    resolve_parameters,
)

HAS_FASTAPI = all(importlib.util.find_spec(name) is not None for name in ("fastapi", "httpx"))


class StudyRegistryTests(unittest.TestCase):
    def test_required_studies_are_registered(self) -> None:
        self.assertTrue({"full_race", "digital_race", "corridor_lap"} <= set(STUDIES))

    def test_every_study_schema_is_consistent(self) -> None:
        for study in STUDIES.values():
            with self.subTest(study=study.study_id):
                self.assertIn("Level-0", study.claim_level)
                self.assertIn(study.primary_metric, {m.name for m in study.metrics})
                self.assertTrue(study.known_limits)
                for p in study.parameters:
                    self.assertTrue(p.unit and p.label and p.group and p.description, p)
                    self.assertLessEqual(p.minimum, p.default)
                    self.assertLessEqual(p.default, p.maximum)
                    self.assertLess(p.minimum, p.maximum, p)
                for m in study.metrics:
                    self.assertIn(m.direction, ("minimize", "maximize"))

    def test_full_race_exposes_contract_parameters(self) -> None:
        names = {p.name for p in get_study("full_race").parameters}
        self.assertIn("commanded_tractive_force_n", names)
        self.assertIn("initial_onboard_energy_j", names)

    def test_full_race_temperature_bounds_cannot_cross(self) -> None:
        study = get_study("full_race")
        derate = study.parameter("derating_start_temperature_k")
        failure = study.parameter("failure_temperature_k")
        self.assertLess(derate.maximum, failure.minimum)

    def test_unknown_study_raises_key_error(self) -> None:
        with self.assertRaises(KeyError):
            get_study("no_such_study")

    def test_to_dict_is_json_ready(self) -> None:
        body = get_study("corridor_lap").to_dict()
        self.assertEqual(body["study_id"], "corridor_lap")
        self.assertIsInstance(body["parameters"], list)
        self.assertEqual(set(body["parameters"][0]), {
            "name", "label", "unit", "default", "minimum", "maximum", "group", "description"})


class ResolveParametersTests(unittest.TestCase):
    def setUp(self) -> None:
        self.study = get_study("full_race")

    def test_missing_parameters_take_defaults(self) -> None:
        resolved = resolve_parameters(self.study, {})
        self.assertEqual(resolved, self.study.defaults())
        self.assertEqual(resolve_parameters(self.study, None), self.study.defaults())

    def test_requested_value_is_kept_exactly(self) -> None:
        resolved = resolve_parameters(self.study, {"commanded_tractive_force_n": 5000})
        self.assertEqual(resolved["commanded_tractive_force_n"], 5000.0)
        self.assertIsInstance(resolved["commanded_tractive_force_n"], float)

    def test_bounds_are_inclusive(self) -> None:
        spec = self.study.parameter("commanded_tractive_force_n")
        for value in (spec.minimum, spec.maximum):
            resolve_parameters(self.study, {spec.name: value})

    def test_rejections_name_the_parameter(self) -> None:
        spec = self.study.parameter("commanded_tractive_force_n")
        cases = {
            "above maximum": ({spec.name: spec.maximum * 10 + 1}, spec.name),
            "below minimum": ({spec.name: spec.minimum - 1}, spec.name),
            "string": ({spec.name: "fast"}, spec.name),
            "boolean": ({spec.name: True}, spec.name),
            "nan": ({spec.name: math.nan}, spec.name),
            "unknown": ({"no_such_parameter": 1.0}, "no_such_parameter"),
        }
        for label, (requested, name) in cases.items():
            with self.subTest(case=label):
                with self.assertRaises(ParameterValidationError) as caught:
                    resolve_parameters(self.study, requested)
                self.assertEqual(caught.exception.parameter, name)
                self.assertIn(name, str(caught.exception))

    def test_non_mapping_is_rejected(self) -> None:
        with self.assertRaises(ParameterValidationError):
            resolve_parameters(self.study, [1, 2])


class FullRaceMappingTests(unittest.TestCase):
    def test_default_inputs_finish_the_race(self) -> None:
        from formula_ultimate.physics.race import run_full_race

        study = get_study("full_race")
        inputs = full_race_inputs(study.defaults(), seed=0)
        self.assertEqual(inputs["vehicle"].commanded_tractive_force_n, 4500.0)
        self.assertEqual(inputs["control"].random_seed, 0)
        result = run_full_race(**inputs)
        self.assertEqual(result.outcome, "finished", result.reason)
        self.assertEqual(result.replay.model_version, study.model_version)

    def test_tractive_force_changes_the_result(self) -> None:
        from formula_ultimate.physics.race import run_full_race

        study = get_study("full_race")
        base = run_full_race(**full_race_inputs(study.defaults(), seed=0))
        faster = run_full_race(**full_race_inputs(
            resolve_parameters(study, {"commanded_tractive_force_n": 6000.0}), seed=0))
        self.assertLess(faster.final_state.time_s, base.final_state.time_s)


@unittest.skipUnless(HAS_FASTAPI, "FastAPI and httpx are not installed")
class StudyRouteTests(unittest.TestCase):
    def setUp(self) -> None:
        from fastapi.testclient import TestClient

        from formula_ultimate.workbench.app import create_app

        self.tmp = Path(tempfile.mkdtemp(prefix="fu-workbench-studies-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.client = TestClient(create_app(self.tmp))

    def test_list_matches_registry(self) -> None:
        response = self.client.get("/api/studies")
        self.assertEqual(response.status_code, 200)
        self.assertEqual([s["study_id"] for s in response.json()], list(STUDIES))

    def test_single_study_and_unknown(self) -> None:
        response = self.client.get("/api/studies/full_race")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["primary_metric"], "race_time_s")
        self.assertEqual(self.client.get("/api/studies/no_such_study").status_code, 404)


if __name__ == "__main__":
    unittest.main()
