"""Workbench AI assistant (Work 311)."""

from __future__ import annotations

import importlib.util
import json
import os
from pathlib import Path
import shutil
import tempfile
import time
import unittest

from formula_ultimate.workbench.assistant import (
    AssistantProviderError,
    AssistantUnavailableError,
    RunNotFinishedError,
    check_suggestions,
    explain_run,
    select_provider,
)
from formula_ultimate.workbench.studies import get_study, resolve_parameters


HAS_FASTAPI = all(importlib.util.find_spec(name) is not None for name in ("fastapi", "httpx"))


class FakeBlock:
    def __init__(self, text, block_type="text"):
        self.type = block_type
        self.text = text


class FakeMessage:
    def __init__(self, text):
        self.content = [FakeBlock(text)]


class FakeClient:
    def __init__(self, reply_text=None, exc=None):
        self.reply_text = reply_text
        self.exc = exc
        self.calls = []

    @property
    def messages(self):
        return self

    def create(self, **kwargs):
        self.calls.append(kwargs)
        if self.exc:
            raise self.exc
        return FakeMessage(self.reply_text)


def make_run(**changes):
    study = get_study("full_race")
    run = {
        "run_id": "run-311",
        "study_id": "full_race",
        "status": "completed",
        "outcome": "finished",
        "parameters": resolve_parameters(study, {}),
        "seed": 7,
        "metrics": {"race_time_s": 123.456, "distance_m": None},
        "claim_level": study.claim_level,
        "error": None,
    }
    run.update(changes)
    return run


class AssistantModuleTests(unittest.TestCase):
    def test_select_provider(self):
        self.assertEqual(select_provider({"FU_ASSISTANT_PROVIDER": "fake"}), "fake")
        self.assertEqual(select_provider({"FU_ASSISTANT_PROVIDER": "FAKE "}), "fake")
        self.assertEqual(select_provider({"ANTHROPIC_API_KEY": "k"}), "anthropic")
        self.assertEqual(select_provider({"FU_ASSISTANT_PROVIDER": "anthropic", "ANTHROPIC_API_KEY": "k"}), "anthropic")
        for environ in ({}, {"FU_ASSISTANT_PROVIDER": "anthropic"}, {"FU_ASSISTANT_PROVIDER": "openai"}):
            with self.assertRaisesRegex(AssistantUnavailableError, "ANTHROPIC_API_KEY"):
                select_provider(environ)

    def test_fake_explain_uses_run_record(self):
        result = explain_run(make_run(), environ={"FU_ASSISTANT_PROVIDER": "fake"})
        self.assertEqual(result["provider"], "fake")
        self.assertIsNone(result["model"])
        self.assertIn("run-311", result["text"])
        self.assertIn("123.456", result["text"])
        self.assertIn("not available", result["text"])
        self.assertIn("not a language model", result["text"])
        study = get_study("full_race")
        for suggestion in result["suggestions"]:
            spec = study.parameter(suggestion["parameter"])
            self.assertTrue(spec.minimum <= suggestion["value"] <= spec.maximum)
            self.assertNotEqual(suggestion["value"], make_run()["parameters"][spec.name])
        self.assertEqual(result["rejected_suggestions"], [])
        self.assertIn("untested", result["evidence_note"].lower())
        self.assertIn("Level-0", result["claim_level"])
        self.assertEqual(result, explain_run(make_run(), environ={"FU_ASSISTANT_PROVIDER": "fake"}))

    def test_fake_suggestion_at_bound(self):
        study = get_study("full_race")
        first = study.parameters[0]
        parameters = resolve_parameters(study, {first.name: first.maximum})
        result = explain_run(make_run(parameters=parameters), environ={"FU_ASSISTANT_PROVIDER": "fake"})
        suggestion = next(item for item in result["suggestions"] if item["parameter"] == first.name)
        self.assertAlmostEqual(suggestion["value"], first.maximum - 0.1 * (first.maximum - first.minimum))
        midpoint = (first.minimum + first.maximum) / 2
        parameters = resolve_parameters(study, {first.name: midpoint})
        result = explain_run(make_run(parameters=parameters), environ={"FU_ASSISTANT_PROVIDER": "fake"})
        self.assertNotIn(first.name, {item["parameter"] for item in result["suggestions"]})

    def test_check_suggestions_rejects_without_clamping(self):
        study = get_study("full_race")
        name = study.parameters[0].name
        spec = study.parameters[0]
        raw = [
            {"parameter": name, "value": spec.default, "rationale": "valid"},
            {"parameter": "unknown", "value": 1, "rationale": "x"},
            {"parameter": name, "value": spec.maximum + 1, "rationale": "x"},
            {"parameter": name, "value": spec.minimum - 1, "rationale": "x"},
            {"parameter": name, "value": True, "rationale": "x"},
            {"parameter": name, "value": "5", "rationale": "x"},
            {"parameter": name, "value": float("nan"), "rationale": "x"},
            {"parameter": name, "value": spec.default, "rationale": "twice"},
            {"parameter": study.parameters[1].name, "value": study.parameters[1].default, "rationale": ""},
            "bad",
        ]
        accepted, rejected = check_suggestions(study, raw)
        self.assertEqual(len(accepted), 1)
        self.assertEqual(accepted[0]["unit"], spec.unit)
        self.assertEqual(len(rejected), 9)
        self.assertEqual(rejected[1]["suggestion"]["value"], spec.maximum + 1)
        self.assertEqual(rejected[2]["suggestion"]["value"], spec.minimum - 1)
        reasons = [item["reason"] for item in rejected]
        self.assertIn("is not a parameter of study full_race", reasons[0])
        self.assertIn("lies outside the study bounds", reasons[1])
        self.assertIn("lies outside the study bounds", reasons[2])
        for index in (3, 4, 5):
            self.assertEqual(reasons[index], f"{name}: value must be a finite number")
        self.assertEqual(reasons[6], f"{name}: suggested twice")
        self.assertEqual(reasons[7], f"{study.parameters[1].name}: rationale must be a non-empty string")
        self.assertEqual(reasons[8], "suggestion must be an object")
        self.assertEqual(rejected[8]["suggestion"], "bad")
        accepted, rejected = check_suggestions(study, {"parameter": name})
        self.assertEqual(accepted, [])
        self.assertEqual(rejected[0]["reason"], "suggestions must be a list")

    def test_anthropic_with_fake_client(self):
        study = get_study("full_race")
        valid = study.parameters[0]
        reply = "```json\n" + json.dumps({
            "text": "A bounded explanation.",
            "suggestions": [
                {"parameter": valid.name, "value": valid.default, "rationale": "probe"},
                {"parameter": valid.name, "value": valid.maximum + 1, "rationale": "bad"},
            ],
        }) + "\n```"
        client = FakeClient(reply)
        result = explain_run(
            make_run(), environ={"ANTHROPIC_API_KEY": "k", "FU_ASSISTANT_MODEL": "claude-test-model"},
            client_factory=lambda: client,
        )
        self.assertEqual(result["provider"], "anthropic")
        self.assertEqual(result["model"], "claude-test-model")
        self.assertEqual(len(result["suggestions"]), 1)
        self.assertEqual(len(result["rejected_suggestions"]), 1)
        self.assertEqual(len(client.calls), 1)
        self.assertEqual(client.calls[0]["model"], "claude-test-model")
        self.assertIsInstance(client.calls[0]["system"], str)
        self.assertIn("run-311", client.calls[0]["messages"][0]["content"])
        self.assertNotIn("api_key", client.calls[0])
        default_client = FakeClient(json.dumps({"text": "ok"}))
        explain_run(make_run(), environ={"ANTHROPIC_API_KEY": "k"}, client_factory=lambda: default_client)
        self.assertEqual(default_client.calls[0]["model"], "claude-sonnet-5-5")

    def test_anthropic_bad_replies_raise_provider_error(self):
        for reply in ("no json here", "[1, 2]", '{"text": ""}'):
            with self.subTest(reply=reply), self.assertRaises(AssistantProviderError):
                explain_run(make_run(), environ={"ANTHROPIC_API_KEY": "k"}, client_factory=lambda r=reply: FakeClient(r))
        with self.assertRaisesRegex(AssistantProviderError, "network down"):
            explain_run(make_run(), environ={"ANTHROPIC_API_KEY": "k"}, client_factory=lambda: FakeClient(exc=RuntimeError("network down")))

        def broken_factory():
            raise RuntimeError("client setup broke")

        with self.assertRaisesRegex(AssistantProviderError, "client setup broke"):
            explain_run(make_run(), environ={"ANTHROPIC_API_KEY": "k"}, client_factory=broken_factory)

    def test_active_run_not_finished(self):
        with self.assertRaises(RunNotFinishedError):
            explain_run(make_run(status="running"), environ={"FU_ASSISTANT_PROVIDER": "fake"})


@unittest.skipUnless(HAS_FASTAPI, "FastAPI is not installed")
class AssistantHttpTests(unittest.TestCase):
    def setUp(self):
        self.data_dir = Path(tempfile.mkdtemp(prefix="fu-workbench-assistant-"))
        self.saved = {key: os.environ.get(key) for key in ("FU_ASSISTANT_PROVIDER", "ANTHROPIC_API_KEY", "FU_ASSISTANT_MODEL")}

    def tearDown(self):
        for key, value in self.saved.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value
        shutil.rmtree(self.data_dir, ignore_errors=True)

    def test_http_contract(self):
        from fastapi.testclient import TestClient
        from formula_ultimate.workbench.app import create_app

        holder = {"client": FakeClient(json.dumps({"text": "Injected reply.", "suggestions": []}))}
        app = create_app(self.data_dir, assistant_client_factory=lambda: holder["client"])
        with TestClient(app) as client:
            response = client.post("/api/runs", json={"study_id": "full_race"})
            self.assertEqual(response.status_code, 202, response.text)
            run_id = response.json()["run_id"]
            deadline = time.monotonic() + 60
            while time.monotonic() < deadline:
                run = client.get(f"/api/runs/{run_id}").json()
                if run["status"] in {"completed", "failed", "invalid"}:
                    break
                time.sleep(0.05)
            self.assertIn(run["status"], {"completed", "failed", "invalid"})
            os.environ["FU_ASSISTANT_PROVIDER"] = "fake"
            body = client.post("/api/assistant/explain", json={"run_id": run_id})
            self.assertEqual(body.status_code, 200, body.text)
            self.assertEqual(body.json()["provider"], "fake")
            self.assertTrue(body.json()["text"].strip())
            bounds = {p["name"]: p for p in client.get("/api/studies/full_race").json()["parameters"]}
            for suggestion in body.json()["suggestions"]:
                self.assertTrue(bounds[suggestion["parameter"]]["minimum"] <= suggestion["value"] <= bounds[suggestion["parameter"]]["maximum"])
            self.assertEqual(client.post("/api/assistant/explain", json={"run_id": "missing"}).status_code, 404)
            self.assertEqual(client.post("/api/assistant/explain", json={"run_id": 5}).status_code, 422)
            os.environ.pop("FU_ASSISTANT_PROVIDER", None)
            os.environ.pop("ANTHROPIC_API_KEY", None)
            unavailable = client.post("/api/assistant/explain", json={"run_id": run_id})
            self.assertEqual(unavailable.status_code, 503)
            self.assertIn("ANTHROPIC_API_KEY", unavailable.text)
            os.environ["ANTHROPIC_API_KEY"] = "test-key-not-real"
            answered = client.post("/api/assistant/explain", json={"run_id": run_id})
            self.assertEqual(answered.status_code, 200, answered.text)
            self.assertEqual(answered.json()["provider"], "anthropic")
            self.assertEqual(answered.json()["text"], "Injected reply.")
            holder["client"] = FakeClient(exc=RuntimeError("network down"))
            failed = client.post("/api/assistant/explain", json={"run_id": run_id})
            self.assertEqual(failed.status_code, 502)
            self.assertIn("network down", failed.text)


if __name__ == "__main__":
    unittest.main()
