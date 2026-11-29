"""Gate 3: any-vendor assistant with access to every internal tool (Work 327).

Protected acceptance suite, added by the project owner for plan Phase 5b
(rows 317a, 317b). It tests public behaviour only; see auto-loop-workbench/GOAL.md,
"Assistant providers and tools". No test calls a real vendor API.
"""

from __future__ import annotations

import os
import re
import shutil
import tempfile
import time
import unittest
from pathlib import Path

TERMINAL = {"completed", "failed", "invalid"}
PROVIDERS = {"fake", "anthropic", "openai", "gemini", "openai_compatible"}
ENV_KEYS = (
    "FU_ASSISTANT_PROVIDER", "FU_ASSISTANT_MODEL", "FU_ASSISTANT_BASE_URL", "FU_ASSISTANT_API_KEY",
    "ANTHROPIC_API_KEY", "OPENAI_API_KEY", "GEMINI_API_KEY", "GOOGLE_API_KEY",
)
SECRET = "sk-acceptance-secret-327-do-not-echo"
EXCLUDED_ROUTES = re.compile(r"^(/api/health$|/api/assistant(/|$))")


class _Env:
    """Save and restore every assistant environment variable around a test."""

    def __init__(self, **values: str) -> None:
        self.values = values

    def __enter__(self) -> None:
        self.saved = {k: os.environ.get(k) for k in ENV_KEYS}
        for k in ENV_KEYS:
            os.environ.pop(k, None)
        os.environ.update(self.values)

    def __exit__(self, *exc: object) -> None:
        for k, v in self.saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


class AssistantToolsContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        from fastapi.testclient import TestClient

        from formula_ultimate.workbench.app import create_app

        cls.data_dir = Path(tempfile.mkdtemp(prefix="fu-workbench-ai-acceptance-"))
        cls.app = create_app(cls.data_dir)
        cls.client = TestClient(cls.app)
        cls.client.__enter__()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.client.__exit__(None, None, None)
        shutil.rmtree(cls.data_dir, ignore_errors=True)

    def chat(self, content: str, **extra: object):
        return self.client.post(
            "/api/assistant/chat", json={"messages": [{"role": "user", "content": content}], **extra}
        )

    # providers -----------------------------------------------------------
    def test_providers_are_listed_without_keys(self) -> None:
        with _Env(OPENAI_API_KEY=SECRET, GEMINI_API_KEY=SECRET):
            response = self.client.get("/api/assistant/providers")
            self.assertEqual(response.status_code, 200, response.text)
            self.assertNotIn(SECRET, response.text)
            rows = {p["provider"]: p for p in response.json()}
            self.assertTrue(PROVIDERS <= set(rows), sorted(rows))
            for row in rows.values():
                self.assertIsInstance(row["configured"], bool)
                self.assertIsInstance(row["default_model"], str)
                self.assertIsInstance(row["key_env"], list)
            self.assertTrue(rows["fake"]["configured"])
            self.assertTrue(rows["openai"]["configured"])
            self.assertTrue(rows["gemini"]["configured"])
            self.assertFalse(rows["anthropic"]["configured"])
            self.assertIn("ANTHROPIC_API_KEY", rows["anthropic"]["key_env"])
            self.assertIn("OPENAI_API_KEY", rows["openai"]["key_env"])

    def test_unconfigured_provider_names_its_key(self) -> None:
        with _Env(FU_ASSISTANT_PROVIDER="fake"):
            response = self.chat("list the studies", provider="openai")
            self.assertEqual(response.status_code, 503, response.text)
            self.assertIn("OPENAI_API_KEY", response.text)
            unknown = self.chat("list the studies", provider="no-such-vendor")
            self.assertEqual(unknown.status_code, 422, unknown.text)

    def test_no_provider_still_names_anthropic_key(self) -> None:
        with _Env():
            response = self.chat("list the studies")
            self.assertEqual(response.status_code, 503, response.text)
            self.assertIn("ANTHROPIC_API_KEY", response.text)

    # tools -----------------------------------------------------------------
    def test_every_internal_capability_has_a_tool(self) -> None:
        response = self.client.get("/api/assistant/tools")
        self.assertEqual(response.status_code, 200, response.text)
        tools = response.json()
        self.assertTrue(tools)
        covered = set()
        names = set()
        for tool in tools:
            self.assertRegex(tool["name"], r"^[a-zA-Z0-9_-]{1,64}$")
            self.assertNotIn(tool["name"], names, "tool names must be unique")
            names.add(tool["name"])
            self.assertTrue(tool["description"].strip())
            self.assertEqual(tool["input_schema"].get("type"), "object")
            self.assertTrue(tool["api"], tool["name"])
            covered.update(tool["api"])
        routes = set()
        for route in self.app.routes:
            path = getattr(route, "path", "")
            if not path.startswith("/api") or EXCLUDED_ROUTES.match(path):
                continue
            for method in getattr(route, "methods", None) or ():
                if method in {"GET", "POST", "PUT", "PATCH", "DELETE"}:
                    routes.add(f"{method} {path}")
        self.assertTrue(routes)
        self.assertEqual(sorted(routes - covered), [], "API routes without a tool")

    # chat ------------------------------------------------------------------
    def test_fake_chat_runs_a_real_study_through_tools(self) -> None:
        with _Env(FU_ASSISTANT_PROVIDER="fake", OPENAI_API_KEY=SECRET):
            before = {r["run_id"] for r in self.client.get("/api/runs").json()}
            response = self.chat("Please run full_race with the default setup and report the result.")
            self.assertEqual(response.status_code, 200, response.text)
            self.assertNotIn(SECRET, response.text)
            body = response.json()
            self.assertEqual(body["provider"], "fake")
            self.assertTrue(body["reply"].strip())
            self.assertIn("Level-0", body["claim_level"])
            self.assertTrue(body["tool_calls"])
            for call in body["tool_calls"]:
                self.assertIsInstance(call["name"], str)
                self.assertIsInstance(call["arguments"], dict)
                self.assertTrue("result" in call or "error" in call)
            new = {r["run_id"] for r in self.client.get("/api/runs").json()} - before
            self.assertEqual(len(new), 1, "the chat must start exactly one real run")
            run_id = new.pop()
            deadline = time.monotonic() + 300
            while True:
                run = self.client.get(f"/api/runs/{run_id}").json()
                if run["status"] in TERMINAL:
                    break
                self.assertLess(time.monotonic(), deadline)
                time.sleep(0.2)
            self.assertEqual(run["study_id"], "full_race")
            self.assertIn(run_id, response.text)
            study = self.client.get("/api/studies/full_race").json()
            value = run["metrics"].get(study["primary_metric"])
            if run["status"] == "completed" and value is not None:
                numbers = [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?", body["reply"])]
                self.assertTrue(
                    any(math_close(n, value) for n in numbers),
                    f"reply should report {study['primary_metric']}={value}: {body['reply']}",
                )

    def test_fake_chat_without_a_study_lists_studies(self) -> None:
        with _Env(FU_ASSISTANT_PROVIDER="fake"):
            response = self.chat("What can I simulate here?")
            self.assertEqual(response.status_code, 200, response.text)
            body = response.json()
            self.assertTrue(body["tool_calls"])
            for study_id in ("full_race", "digital_race", "corridor_lap"):
                self.assertIn(study_id, body["reply"])

    def test_tool_call_limit_is_validated(self) -> None:
        with _Env(FU_ASSISTANT_PROVIDER="fake"):
            for bad in (13, -1):
                response = self.chat("list the studies", max_tool_calls=bad)
                self.assertEqual(response.status_code, 422, response.text)
                self.assertIn("max_tool_calls", response.text)
            none = self.chat("Please run full_race.", max_tool_calls=0)
            self.assertEqual(none.status_code, 200, none.text)
            self.assertEqual(none.json()["tool_calls"], [])


def math_close(a: float, b: float) -> bool:
    return abs(a - b) <= max(1e-6, 0.005 * abs(b))


if __name__ == "__main__":
    unittest.main()
