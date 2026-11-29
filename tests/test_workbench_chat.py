"""Assistant tool registry and bounded chat loop tests."""

from __future__ import annotations

import copy
import importlib.util
import os
from pathlib import Path
import shutil
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock

HAS_FASTAPI = all(importlib.util.find_spec(name) is not None for name in ("fastapi", "httpx"))
ENVIRONMENT_KEYS = (
    "FU_ASSISTANT_PROVIDER", "FU_ASSISTANT_MODEL", "FU_ASSISTANT_BASE_URL", "FU_ASSISTANT_API_KEY",
    "ANTHROPIC_API_KEY", "OPENAI_API_KEY", "GEMINI_API_KEY", "GOOGLE_API_KEY",
)


@unittest.skipUnless(HAS_FASTAPI, "FastAPI and httpx are optional")
class WorkbenchChatTests(unittest.TestCase):
    def setUp(self) -> None:
        from fastapi.testclient import TestClient
        from formula_ultimate.workbench.app import create_app

        self._saved_environment = {key: os.environ[key] for key in ENVIRONMENT_KEYS if key in os.environ}
        for key in ENVIRONMENT_KEYS:
            os.environ.pop(key, None)
        self.data_dir = self._new_data_dir("fu-workbench-chat-")
        self.client = TestClient(create_app(self.data_dir))
        self.client.__enter__()

    def tearDown(self) -> None:
        self.client.__exit__(None, None, None)
        self._clear_data_dir()
        for key in ENVIRONMENT_KEYS:
            os.environ.pop(key, None)
        os.environ.update(self._saved_environment)

    def _client_for(self, **kwargs):
        from fastapi.testclient import TestClient
        from formula_ultimate.workbench.app import create_app

        data_dir = self._new_data_dir("fu-workbench-chat-vendor-")
        client = TestClient(create_app(data_dir, **kwargs))
        client.__enter__()
        self.addCleanup(lambda: client.__exit__(None, None, None))
        self.addCleanup(lambda: shutil.rmtree(data_dir, ignore_errors=True))
        return client

    def _new_data_dir(self, prefix: str) -> Path:
        data_dir = Path.cwd() / "test-temp"
        self._clear_data_dir(data_dir)
        return data_dir

    def _clear_data_dir(self, data_dir: Path | None = None) -> None:
        root = data_dir or getattr(self, "data_dir", Path.cwd() / "test-temp")
        for name in ("runs", "setups", "sweeps"):
            shutil.rmtree(root / name, ignore_errors=True)

    def test_catalog_covers_non_assistant_api_routes(self) -> None:
        catalog = self.client.get("/api/assistant/tools").json()
        names = [item["name"] for item in catalog]
        self.assertEqual(len(names), len(set(names)))
        documented = {api for item in catalog for api in item["api"]}
        actual = {
            f"{method} {route.path}"
            for route in self.client.app.routes
            if getattr(route, "path", "").startswith("/api/")
            and route.path != "/api/health"
            and not route.path.startswith("/api/assistant/")
            for method in route.methods
        }
        all_routes = {
            f"{method} {route.path}"
            for route in self.client.app.routes
            if getattr(route, "path", "").startswith("/api/")
            and route.path != "/api/health"
            for method in route.methods
        }
        self.assertTrue(actual <= documented)
        self.assertTrue(documented <= all_routes)
        for item in catalog:
            self.assertRegex(item["name"], r"^[a-zA-Z0-9_-]{1,64}$")
            self.assertEqual(item["input_schema"]["type"], "object")

    def test_fake_chat_starts_and_waits_for_run(self) -> None:
        response = self.client.post("/api/assistant/chat", json={
            "provider": "fake", "messages": [{"role": "user", "content": "run corridor_lap"}],
        })
        self.assertEqual(response.status_code, 200, response.text)
        body = response.json()
        self.assertEqual(body["provider"], "fake")
        self.assertEqual(len(body["runs_started"]), 1)
        self.assertIn(body["runs_started"][0], body["reply"])
        self.assertIn("Level-0", body["reply"])

    def test_limits_are_validated_before_provider_selection(self) -> None:
        for value in (13, -1, True, 1.5):
            response = self.client.post("/api/assistant/chat", json={
                "messages": [{"role": "user", "content": "hello"}],
                "provider": "fake", "max_tool_calls": value,
            })
            self.assertEqual(response.status_code, 422)
            self.assertIn("max_tool_calls", response.text)
        response = self.client.post("/api/assistant/chat", json={
            "messages": [{"role": "user", "content": "hello"}],
            "provider": "fake", "max_tool_calls": 0,
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["tool_calls"], [])

    def test_tool_errors_are_model_visible_and_level_labeled(self) -> None:
        from formula_ultimate.workbench.tools import ToolContext, execute_tool

        tools = {item.name: item for item in self.client.app.state.assistant_tools}
        result = execute_tool(ToolContext(self.client.app, max_runs=0), tools, "start_run", {"study_id": "full_race"})
        self.assertIn("max_runs", result["error"])
        result = execute_tool(ToolContext(self.client.app), tools, "list_studies", {})
        self.assertIn("Level-0", result["result"]["claim_level"])

    def test_tool_catalog_and_execute_tool_failures_are_bounded(self) -> None:
        from formula_ultimate.workbench.tools import ToolContext, execute_tool

        tools = {item.name: item for item in self.client.app.state.assistant_tools}
        ctx = ToolContext(self.client.app)
        self.assertIn("error", execute_tool(ctx, tools, "missing", {}))
        self.assertIn("error", execute_tool(ctx, tools, "list_studies", []))
        self.assertIn("404", execute_tool(ctx, tools, "get_run", {"run_id": "missing"})["error"])
        self.assertIn("error", execute_tool(ctx, tools, "get_study", {}))
        ctx = ToolContext(self.client.app)
        result = execute_tool(ctx, tools, "start_run", {"study_id": "missing"})
        self.assertIn("404", result["error"])
        self.assertEqual(ctx.runs_started, 0)

    def test_max_runs_budget_and_message_validation_through_http(self) -> None:
        response = self.client.post("/api/assistant/chat", json={
            "provider": "fake", "max_runs": 0,
            "messages": [{"role": "user", "content": "run corridor_lap"}],
        })
        self.assertEqual(response.status_code, 200, response.text)
        body = response.json()
        self.assertIn("max_runs", body["tool_calls"][0]["error"])
        self.assertEqual(self.client.get("/api/runs").json(), [])

        response = self.client.post("/api/assistant/chat", json={
            "provider": "fake", "max_runs": 51,
            "messages": [{"role": "user", "content": "hello"}],
        })
        self.assertEqual(response.status_code, 422)
        self.assertIn("max_runs", response.text)
        bad_messages = [
            {}, {"messages": []},
            {"messages": [{"role": "assistant", "content": "done"}]},
            {"messages": [{"role": "user", "content": 3}]},
        ]
        for payload in bad_messages:
            with self.subTest(payload=payload):
                response = self.client.post("/api/assistant/chat", json={"provider": "fake", **payload})
                self.assertEqual(response.status_code, 422)
                self.assertIn("messages", response.text)

    def test_fake_without_study_id_lists_studies(self) -> None:
        response = self.client.post("/api/assistant/chat", json={
            "provider": "fake", "messages": [{"role": "user", "content": "what can I simulate?"}],
        })
        self.assertEqual(response.status_code, 200, response.text)
        body = response.json()
        for study_id in ("full_race", "digital_race", "corridor_lap"):
            self.assertIn(study_id, body["reply"])
        self.assertEqual([call["name"] for call in body["tool_calls"]], ["list_studies"])
        self.assertEqual(body["runs_started"], [])

    def test_multi_turn_fake_uses_only_last_user_message(self) -> None:
        response = self.client.post("/api/assistant/chat", json={
            "provider": "fake", "messages": [
                {"role": "user", "content": "run corridor_lap"},
                {"role": "assistant", "content": "done"},
                {"role": "user", "content": "what can I simulate?"},
            ],
        })
        self.assertEqual(response.status_code, 200, response.text)
        body = response.json()
        self.assertEqual([call["name"] for call in body["tool_calls"]], ["list_studies"])
        self.assertEqual(body["runs_started"], [])

    def test_limit_loop_records_only_executed_calls(self) -> None:
        from formula_ultimate.workbench import chat as chat_module
        from formula_ultimate.workbench.providers import AssistantProvider, ProviderReply, ToolCall

        class RepeatingProvider(AssistantProvider):
            name = "repeating"
            model = "test-model"

            def __init__(self):
                self.seen = []

            def complete(self, system, messages, tools, max_tokens=2000):
                self.seen.append(copy.deepcopy(messages))
                return ProviderReply("", [ToolCall(f"call-{len(self.seen)}", "list_studies", {})])

        provider = RepeatingProvider()
        with mock.patch.object(chat_module, "build_provider", return_value=provider):
            response = self.client.post("/api/assistant/chat", json={
                "provider": "fake", "max_tool_calls": 3,
                "messages": [{"role": "user", "content": "repeat"}],
            })
        self.assertEqual(response.status_code, 200, response.text)
        body = response.json()
        self.assertEqual(len(body["tool_calls"]), 3)
        self.assertEqual(body["reply"], chat_module.LIMIT_REPLY)
        self.assertLessEqual(len(provider.seen), 5)
        for messages in provider.seen:
            tool_ids = {item["tool_call_id"] for item in messages if item.get("role") == "tool"}
            for message in messages:
                if message.get("role") == "assistant":
                    self.assertTrue({call.id for call in message.get("tool_calls", [])} <= tool_ids)

    def test_openai_native_tool_calling_through_http(self) -> None:
        calls = []

        class Completions:
            def create(self, **kwargs):
                calls.append(kwargs)
                message = SimpleNamespace(
                    content=None if len(calls) == 1 else "done",
                    tool_calls=[] if len(calls) > 1 else [SimpleNamespace(
                        id="call_1", function=SimpleNamespace(name="list_studies", arguments="{}"),
                    )],
                )
                return SimpleNamespace(choices=[SimpleNamespace(message=message)])

        os.environ["OPENAI_API_KEY"] = "sk-test-330-secret"
        client = self._client_for(assistant_client_factories={"openai": lambda: SimpleNamespace(
            chat=SimpleNamespace(completions=Completions()),
        )})
        response = client.post("/api/assistant/chat", json={
            "provider": "openai", "messages": [{"role": "user", "content": "list studies"}],
        })
        self.assertEqual(response.status_code, 200, response.text)
        body = response.json()
        self.assertEqual(body["tool_calls"][0]["name"], "list_studies")
        self.assertIn("result", body["tool_calls"][0])
        self.assertTrue(any(item.get("role") == "tool" and item.get("tool_call_id") == "call_1" for item in calls[1]["messages"]))
        self.assertEqual(calls[0]["tools"][0]["type"], "function")
        self.assertNotIn("sk-test-330-secret", response.text)

    def test_openai_compatible_native_tool_calling_through_http(self) -> None:
        calls = []

        class Completions:
            def create(self, **kwargs):
                calls.append(kwargs)
                message = SimpleNamespace(
                    content="done" if len(calls) > 1 else None,
                    tool_calls=[] if len(calls) > 1 else [SimpleNamespace(
                        id="call_1", function=SimpleNamespace(name="list_studies", arguments="{}"),
                    )],
                )
                return SimpleNamespace(choices=[SimpleNamespace(message=message)])

        os.environ.update({"FU_ASSISTANT_BASE_URL": "http://127.0.0.1:9/v1", "FU_ASSISTANT_MODEL": "local-model", "FU_ASSISTANT_API_KEY": "sk-test-330-secret"})
        client = self._client_for(assistant_client_factories={"openai_compatible": lambda: SimpleNamespace(
            chat=SimpleNamespace(completions=Completions()),
        )})
        response = client.post("/api/assistant/chat", json={
            "provider": "openai_compatible", "messages": [{"role": "user", "content": "list studies"}],
        })
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(calls[0]["model"], "local-model")
        self.assertEqual(response.json()["tool_calls"][0]["name"], "list_studies")

    def test_anthropic_native_tool_calling_through_http(self) -> None:
        calls = []

        class Messages:
            def create(self, **kwargs):
                calls.append(kwargs)
                content = ([SimpleNamespace(type="tool_use", id="toolu_1", name="list_studies", input={})]
                           if len(calls) == 1 else [SimpleNamespace(type="text", text="done")])
                return SimpleNamespace(content=content)

        os.environ["ANTHROPIC_API_KEY"] = "sk-test-330-secret"
        client = self._client_for(assistant_client_factories={"anthropic": lambda: SimpleNamespace(messages=Messages())})
        response = client.post("/api/assistant/chat", json={
            "provider": "anthropic", "messages": [{"role": "user", "content": "list studies"}],
        })
        self.assertEqual(response.status_code, 200, response.text)
        self.assertTrue(calls[0]["tools"] and calls[1]["tools"])
        last = calls[1]["messages"][-1]
        self.assertEqual(last["role"], "user")
        self.assertEqual(last["content"][0]["tool_use_id"], "toolu_1")
        self.assertEqual(response.json()["tool_calls"][0]["name"], "list_studies")

    def test_gemini_native_tool_calling_through_http(self) -> None:
        requests = []

        class Response:
            status_code = 200
            text = "ok"

            def __init__(self, data):
                self.data = data

            def json(self):
                return self.data

        class HttpClient:
            def post(self, url, headers=None, json=None, timeout=None):
                requests.append({"url": url, "headers": headers, "json": json, "timeout": timeout})
                if len(requests) == 1:
                    data = {"candidates": [{"content": {"parts": [{"functionCall": {"name": "list_studies", "args": {}}}]}}]}
                else:
                    data = {"candidates": [{"content": {"parts": [{"text": "done"}]}}]}
                return Response(data)

        os.environ["GEMINI_API_KEY"] = "sk-test-330-secret"
        client = self._client_for(assistant_http_client=HttpClient())
        response = client.post("/api/assistant/chat", json={
            "provider": "gemini", "messages": [{"role": "user", "content": "list studies"}],
        })
        self.assertEqual(response.status_code, 200, response.text)
        parts = requests[1]["json"]["contents"][-1]["parts"]
        self.assertEqual(parts[0]["functionResponse"]["name"], "list_studies")
        self.assertNotIn("sk-test-330-secret", response.text)

    def test_invalid_vendor_arguments_are_recorded_without_http_500(self) -> None:
        class Completions:
            @staticmethod
            def create(**kwargs):
                return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(
                    content=None,
                    tool_calls=[SimpleNamespace(id="bad", function=SimpleNamespace(name="list_studies", arguments="not json"))],
                ))])

        os.environ["OPENAI_API_KEY"] = "sk-test-330-secret"
        client = self._client_for(assistant_client_factories={"openai": lambda: SimpleNamespace(
            chat=SimpleNamespace(completions=Completions()),
        )})
        response = client.post("/api/assistant/chat", json={
            "provider": "openai", "messages": [{"role": "user", "content": "list studies"}],
        })
        self.assertEqual(response.status_code, 200, response.text)
        call = response.json()["tool_calls"][0]
        self.assertIn("error", call)
        self.assertNotIn("500", response.text)

    def test_provider_failure_is_502_and_scrubbed(self) -> None:
        class Completions:
            @staticmethod
            def create(**kwargs):
                raise RuntimeError("boom sk-test-330-secret")

        os.environ["OPENAI_API_KEY"] = "sk-test-330-secret"
        client = self._client_for(assistant_client_factories={"openai": lambda: SimpleNamespace(
            chat=SimpleNamespace(completions=Completions()),
        )})
        response = client.post("/api/assistant/chat", json={
            "provider": "openai", "messages": [{"role": "user", "content": "list studies"}],
        })
        self.assertEqual(response.status_code, 502)
        self.assertNotIn("sk-test-330-secret", response.text)


if __name__ == "__main__":
    unittest.main()
