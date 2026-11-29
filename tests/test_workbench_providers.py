"""Provider contract tests for Work 329."""

from __future__ import annotations

import importlib.util
import json
import os
from pathlib import Path
import shutil
from types import SimpleNamespace
import tempfile
import unittest
from unittest import mock

try:
    import fastapi  # noqa: F401
except ImportError:
    raise unittest.SkipTest("FastAPI is not installed")

HAS_HTTPX = importlib.util.find_spec("httpx") is not None
HAS_OPENAI = importlib.util.find_spec("openai") is not None
HAS_ANTHROPIC = importlib.util.find_spec("anthropic") is not None

from formula_ultimate.workbench.providers import (
    AnthropicProvider, AssistantProviderError, AssistantUnavailableError,
    GeminiProvider, OpenAIProvider, ToolCall, ToolSpec, UnknownProviderError,
    build_provider, list_providers, resolve_provider_name,
)


def make_run(**changes):
    from formula_ultimate.workbench.studies import get_study, resolve_parameters
    study = get_study("full_race")
    run = {"run_id": "run-329", "study_id": "full_race", "status": "completed",
           "outcome": "finished", "parameters": resolve_parameters(study, {}),
           "seed": 7, "metrics": {"race_time_s": 123.456, "distance_m": None},
           "claim_level": study.claim_level, "error": None}
    run.update(changes)
    return run


class ProviderContractTests(unittest.TestCase):
    def test_list_providers(self):
        rows = list_providers({})
        self.assertEqual([r["provider"] for r in rows], ["fake", "anthropic", "openai", "gemini", "openai_compatible"])
        self.assertTrue(rows[0]["configured"])
        self.assertFalse(any(r["selected"] for r in rows))
        self.assertEqual(rows[1]["key_env"], ["ANTHROPIC_API_KEY"])
        self.assertEqual(rows[2]["key_env"], ["OPENAI_API_KEY"])
        self.assertEqual(rows[3]["key_env"], ["GEMINI_API_KEY", "GOOGLE_API_KEY"])
        self.assertEqual(rows[4]["base_url_env"], "FU_ASSISTANT_BASE_URL")
        rows = list_providers({"OPENAI_API_KEY": "sk-test-329", "FU_ASSISTANT_MODEL": "custom"})
        self.assertTrue(rows[2]["selected"])
        self.assertEqual(rows[2]["default_model"], "custom")
        self.assertEqual(rows[1]["default_model"], "claude-sonnet-5-5")
        self.assertTrue(list_providers({"GOOGLE_API_KEY": "g"})[3]["configured"])
        self.assertFalse(list_providers({"OPENAI_API_KEY": "o"})[1]["configured"])
        self.assertNotIn("sk-test-329", json.dumps(rows))

    def test_resolve_provider_name(self):
        self.assertEqual(resolve_provider_name(None, {"FU_ASSISTANT_PROVIDER": "gemini", "GEMINI_API_KEY": "g"}), "gemini")
        self.assertEqual(resolve_provider_name(" OpenAI ", {"FU_ASSISTANT_PROVIDER": "gemini", "OPENAI_API_KEY": "o"}), "openai")
        with self.assertRaisesRegex(AssistantUnavailableError, "ANTHROPIC_API_KEY"):
            resolve_provider_name(None, {"FU_ASSISTANT_PROVIDER": "unknown"})
        for name, key in (("anthropic", "ANTHROPIC_API_KEY"), ("openai", "OPENAI_API_KEY"), ("gemini", "GEMINI_API_KEY"), ("openai_compatible", "FU_ASSISTANT_BASE_URL")):
            with self.subTest(name=name), self.assertRaisesRegex(AssistantUnavailableError, f"{key}.*ANTHROPIC_API_KEY"):
                resolve_provider_name(name, {})
        self.assertEqual(resolve_provider_name(None, {"OPENAI_API_KEY": "o", "GEMINI_API_KEY": "g", "FU_ASSISTANT_BASE_URL": "http://local"}), "openai")
        self.assertEqual(resolve_provider_name(None, {"GEMINI_API_KEY": "g", "FU_ASSISTANT_BASE_URL": "http://local"}), "gemini")
        self.assertEqual(resolve_provider_name(None, {"FU_ASSISTANT_BASE_URL": "http://local"}), "openai_compatible")
        with self.assertRaises(UnknownProviderError):
            resolve_provider_name("nope", {})

    @unittest.skipUnless(HAS_ANTHROPIC, "anthropic is not installed")
    def test_anthropic_conversion_response_tools_and_scrubbing(self):
        class Messages:
            calls = []
            @classmethod
            def create(cls, **kwargs):
                cls.calls.append(kwargs)
                return SimpleNamespace(content=[SimpleNamespace(type="text", text="ok"), SimpleNamespace(type="tool_use", id="u1", name="first", input={"x": 1}), SimpleNamespace(type="tool_use", id="u2", name="second", input={"y": 2})])
        class Client:
            messages = Messages
        messages = [{"role": "user", "content": "u"}, {"role": "assistant", "content": "a", "tool_calls": [ToolCall("u1", "first", {"x": 1}), ToolCall("u2", "second", {"y": 2})]}, {"role": "tool", "tool_call_id": "u1", "name": "first", "content": "one"}, {"role": "tool", "tool_call_id": "u2", "name": "second", "content": "two"}, {"role": "user", "content": "next"}]
        tools = [ToolSpec("first", "first tool", {"type": "object", "properties": {"x": {"type": "number"}}})]
        reply = AnthropicProvider("m", Client(), secrets=("sk-test-329",)).complete("sys", messages, tools)
        kwargs = Messages.calls[-1]
        self.assertEqual(kwargs["messages"][1]["content"], [{"type": "text", "text": "a"}, {"type": "tool_use", "id": "u1", "name": "first", "input": {"x": 1}}, {"type": "tool_use", "id": "u2", "name": "second", "input": {"y": 2}}])
        self.assertEqual(kwargs["messages"][2], {"role": "user", "content": [{"type": "tool_result", "tool_use_id": "u1", "content": "one"}, {"type": "tool_result", "tool_use_id": "u2", "content": "two"}]})
        self.assertEqual(kwargs["tools"][0], {"name": "first", "description": "first tool", "input_schema": tools[0].input_schema})
        self.assertEqual((reply.text, [c.id for c in reply.tool_calls]), ("ok", ["u1", "u2"]))
        AnthropicProvider("m", Client()).complete("sys", [{"role": "user", "content": "u"}], [])
        self.assertNotIn("tools", Messages.calls[-1])
        class BadArgsClient:
            class messages:
                @staticmethod
                def create(**kwargs):
                    return SimpleNamespace(content=[SimpleNamespace(type="tool_use", id="bad", name="run", input=[1])])
        bad_args = AnthropicProvider("m", BadArgsClient()).complete("sys", [], [])
        self.assertEqual(bad_args.tool_calls[0].arguments, {})
        self.assertIsNotNone(bad_args.tool_calls[0].error)
        class BadClient:
            class messages:
                @staticmethod
                def create(**kwargs):
                    raise RuntimeError("secret sk-test-329 leaked")
        with self.assertRaisesRegex(AssistantProviderError, r"\*\*\*") as caught:
            AnthropicProvider("m", BadClient(), secrets=("sk-test-329",)).complete("sys", [], [])
        self.assertNotIn("sk-test-329", str(caught.exception))

    @unittest.skipUnless(HAS_OPENAI, "openai is not installed")
    def test_openai_conversion_tools_json_content_and_scrubbing(self):
        seen = {}
        message = SimpleNamespace(content=None, tool_calls=[SimpleNamespace(id="c1", function=SimpleNamespace(name="run", arguments='{"n": 2}'))])
        class Completions:
            @staticmethod
            def create(**kwargs):
                seen.update(kwargs)
                return SimpleNamespace(choices=[SimpleNamespace(message=message)])
        client = SimpleNamespace(chat=SimpleNamespace(completions=Completions()))
        tools = [ToolSpec("run", "run it", {"type": "object", "properties": {"n": {"type": "integer"}}})]
        reply = OpenAIProvider("m", client, secrets=("sk-test-329",)).complete("sys", [{"role": "assistant", "content": "", "tool_calls": [ToolCall("c1", "run", {"n": 2})]}, {"role": "tool", "tool_call_id": "c1", "content": "{}"}], tools)
        self.assertEqual(seen["messages"][0], {"role": "system", "content": "sys"})
        self.assertEqual(seen["messages"][1]["tool_calls"][0]["type"], "function")
        self.assertEqual(json.loads(seen["messages"][1]["tool_calls"][0]["function"]["arguments"]), {"n": 2})
        self.assertEqual(seen["messages"][2]["tool_call_id"], "c1")
        self.assertEqual(seen["tools"], [{"type": "function", "function": {"name": "run", "description": "run it", "parameters": tools[0].input_schema}}])
        self.assertEqual((reply.text, reply.tool_calls[0].arguments), ("", {"n": 2}))
        message.tool_calls[0].function.arguments = "[1]"
        bad = OpenAIProvider("m", client).complete("sys", [], [])
        self.assertEqual(bad.tool_calls[0].arguments, {})
        self.assertIsNotNone(bad.tool_calls[0].error)
        class BadCompletions:
            @staticmethod
            def create(**kwargs):
                raise RuntimeError("secret sk-test-329 leaked")
        with self.assertRaisesRegex(AssistantProviderError, r"\*\*\*") as caught:
            OpenAIProvider("m", SimpleNamespace(chat=SimpleNamespace(completions=BadCompletions())), secrets=("sk-test-329",)).complete("sys", [], [])
        self.assertNotIn("sk-test-329", str(caught.exception))
        with self.assertRaisesRegex(AssistantUnavailableError, "FU_ASSISTANT_MODEL"):
            build_provider("openai_compatible", {"FU_ASSISTANT_BASE_URL": "http://local", "FU_ASSISTANT_MODEL": ""}, client_factories={"openai_compatible": lambda: client})

    @unittest.skipUnless(HAS_HTTPX, "httpx is not installed")
    def test_gemini_request_schema_response_and_errors(self):
        import httpx
        seen = {}
        def handler(request):
            seen["request"] = request
            return httpx.Response(200, json={"candidates": [{"content": {"parts": [{"text": "ok"}, {"functionCall": {"name": "run", "args": {"n": 2}}}]}}]})
        schema = {"type": "object", "title": "Root", "default": {}, "properties": {"item": {"type": "array", "title": "Item", "items": {"type": "string", "default": "x", "additionalProperties": False}}, "n": {"type": "integer", "additionalProperties": False}}, "additionalProperties": False}
        messages = [{"role": "user", "content": "u"}, {"role": "assistant", "content": "a", "tool_calls": [ToolCall("c", "run", {"n": 2})]}, {"role": "tool", "name": "run", "tool_call_id": "c", "content": '{"result": 3}'}, {"role": "user", "content": "next"}]
        reply = GeminiProvider("gemini-2.5-flash", "g-secret", http_client=httpx.Client(transport=httpx.MockTransport(handler))).complete("sys", messages, [ToolSpec("run", "run it", schema)], max_tokens=321)
        body = json.loads(seen["request"].content)
        self.assertEqual([x["role"] for x in body["contents"]], ["user", "model", "user", "user"])
        self.assertIn("functionCall", body["contents"][1]["parts"][1])
        self.assertEqual(body["contents"][2]["parts"][0]["functionResponse"]["response"], {"result": {"result": 3}})
        self.assertEqual(body["systemInstruction"]["parts"][0]["text"], "sys")
        self.assertEqual(body["generationConfig"]["maxOutputTokens"], 321)
        encoded = json.dumps(body["tools"])
        self.assertNotIn("additionalProperties", encoded)
        self.assertNotIn('"title"', encoded)
        self.assertNotIn('"default"', encoded)
        self.assertEqual(seen["request"].headers["x-goog-api-key"], "g-secret")
        self.assertNotIn("g-secret", str(seen["request"].url))
        self.assertEqual(reply.tool_calls[0].name, "run")
        GeminiProvider("m", "g-secret", http_client=httpx.Client(transport=httpx.MockTransport(handler))).complete("sys", [{"role": "tool", "name": "run", "content": "plain"}], [])
        plain_body = json.loads(seen["request"].content)
        self.assertEqual(plain_body["contents"][0]["parts"][0]["functionResponse"]["response"], {"result": "plain"})
        def error_handler(request):
            return httpx.Response(500, text="g-secret echoed")
        with self.assertRaisesRegex(AssistantProviderError, "500") as caught:
            GeminiProvider("m", "g-secret", http_client=httpx.Client(transport=httpx.MockTransport(error_handler))).complete("s", [], [])
        self.assertNotIn("g-secret", str(caught.exception))
        with self.assertRaises(AssistantProviderError):
            GeminiProvider("m", "k", http_client=httpx.Client(transport=httpx.MockTransport(lambda request: httpx.Response(200, json={})))).complete("s", [], [])

    def test_build_provider_model_keys_fake_missing_sdk_and_factory_error(self):
        client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=lambda **kwargs: SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content="ok", tool_calls=[]))]))))
        factory = lambda: client
        self.assertEqual(build_provider("openai", {"OPENAI_API_KEY": "o", "FU_ASSISTANT_MODEL": "env"}, model="explicit", client_factories={"openai": factory}).model, "explicit")
        self.assertEqual(build_provider("openai", {"OPENAI_API_KEY": "o", "FU_ASSISTANT_MODEL": "env"}, client_factories={"openai": factory}).model, "env")
        self.assertEqual(build_provider("openai", {"OPENAI_API_KEY": "o"}, client_factories={"openai": factory}).model, "gpt-5")
        fake = build_provider("fake", {})
        self.assertTrue(fake.complete("s", [], []).text)
        self.assertEqual(fake.complete("s", [], []).tool_calls, [])
        with mock.patch.dict("sys.modules", {"openai": None}):
            with self.assertRaisesRegex(AssistantUnavailableError, "openai package"):
                build_provider("openai", {"OPENAI_API_KEY": "o"})
        with self.assertRaises(AssistantProviderError) as caught:
            build_provider("openai", {"OPENAI_API_KEY": "sk-test-329"}, client_factories={"openai": lambda: (_ for _ in ()).throw(RuntimeError("factory received sk-test-329"))})
        self.assertNotIn("sk-test-329", str(caught.exception))
        if HAS_HTTPX:
            import httpx
            seen = {}
            def handler(request):
                seen["request"] = request
                return httpx.Response(200, json={"candidates": [{"content": {"parts": [{"text": "ok"}]}}]})
            build_provider("gemini", {"GOOGLE_API_KEY": "google-only"}, http_client=httpx.Client(transport=httpx.MockTransport(handler))).complete("s", [], [])
            self.assertEqual(seen["request"].headers["x-goog-api-key"], "google-only")

    def test_explain_run_openai_json_and_non_json(self):
        from formula_ultimate.workbench.assistant import AssistantProviderError, explain_run
        from formula_ultimate.workbench.studies import get_study
        valid = get_study("full_race").parameters[0]
        reply = json.dumps({"text": "explained", "suggestions": [{"parameter": valid.name, "value": valid.default, "rationale": "valid"}, {"parameter": valid.name, "value": valid.maximum + 1, "rationale": "bad"}]})
        client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=lambda **kwargs: SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=reply, tool_calls=[]))]))))
        result = explain_run(make_run(), environ={"OPENAI_API_KEY": "sk-test-329"}, provider="openai", client_factories={"openai": lambda: client})
        self.assertEqual((result["provider"], result["model"], result["text"]), ("openai", "gpt-5", "explained"))
        self.assertEqual((len(result["suggestions"]), len(result["rejected_suggestions"])), (1, 1))
        bad_client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=lambda **kwargs: SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content="not json", tool_calls=[]))]))))
        with self.assertRaisesRegex(AssistantProviderError, "^openai reply was not the expected JSON object"):
            explain_run(make_run(), environ={"OPENAI_API_KEY": "sk-test-329"}, provider="openai", client_factories={"openai": lambda: bad_client})

    def test_explain_auto_selects_only_anthropic(self):
        from formula_ultimate.workbench.assistant import explain_run, select_provider
        calls = []
        client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=lambda **kwargs: calls.append(kwargs))))
        environ = {"OPENAI_API_KEY": "sk-test-329", "GEMINI_API_KEY": "g-test-329"}
        with self.assertRaisesRegex(AssistantUnavailableError, "ANTHROPIC_API_KEY"):
            select_provider(environ)
        with self.assertRaisesRegex(AssistantUnavailableError, "ANTHROPIC_API_KEY"):
            explain_run(make_run(), environ=environ, client_factories={"openai": lambda: client})
        self.assertEqual(calls, [])
        self.assertEqual(select_provider({**environ, "FU_ASSISTANT_PROVIDER": "openai"}), "openai")
        self.assertEqual(resolve_provider_name(None, environ), "openai")

    def test_api_route(self):
        from fastapi.testclient import TestClient
        from formula_ultimate.workbench.app import create_app
        path = Path(tempfile.mkdtemp(prefix="fu-workbench-provider-"))
        try:
            app = create_app(path)
            with TestClient(app) as client:
                with mock.patch.dict(os.environ, {"OPENAI_API_KEY": "secret-329"}, clear=False):
                    response = client.get("/api/assistant/providers")
                self.assertEqual(response.status_code, 200)
                self.assertEqual(len(response.json()), 5)
                self.assertNotIn("secret-329", response.text)
        finally:
            shutil.rmtree(path, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
