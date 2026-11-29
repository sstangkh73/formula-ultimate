"""Custom URL providers and in-app saved keys (Work 334)."""

from __future__ import annotations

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

from formula_ultimate.workbench.providers import (
    AnthropicProvider, AssistantUnavailableError, OpenAIProvider, UnknownProviderError,
    build_provider, custom_providers, list_providers, resolve_provider_name,
)
from formula_ultimate.workbench.settings import (
    AssistantSettings, SettingsValidationError, format_env_text, parse_env_text,
    read_env_file, save_provider, validate_base_url, write_env_file,
)

KEY = "sk-custom-334-secret"
DEEPSEEK = {
    "FU_CUSTOM_PROVIDERS": "deepseek, ollama,anthropic,Bad-Id,deepseek",
    "FU_CUSTOM_DEEPSEEK_LABEL": "DeepSeek",
    "FU_CUSTOM_DEEPSEEK_BASE_URL": "https://api.deepseek.com",
    "FU_CUSTOM_DEEPSEEK_API_KEY": KEY,
    "FU_CUSTOM_DEEPSEEK_MODEL": "deepseek-chat",
    "FU_CUSTOM_OLLAMA_BASE_URL": "http://localhost:11434/v1",
}


class EnvFileTests(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp(prefix="fu-env-334-"))
        self.addCleanup(shutil.rmtree, self.dir, ignore_errors=True)

    def test_round_trip_quotes_and_escapes(self):
        values = {"B_KEY": 'a"b\\c #x', "A_KEY": "", "C": "plain"}
        path = self.dir / "sub" / ".env"
        write_env_file(path, values)
        self.assertEqual(read_env_file(path), values)
        text = path.read_text(encoding="utf-8")
        self.assertTrue(text.startswith("# Formula Ultimate Workbench"))
        self.assertLess(text.index("A_KEY"), text.index("B_KEY"))
        self.assertEqual(list(self.dir.joinpath("sub").glob("*.tmp")), [])

    def test_parse_handwritten_lines(self):
        parsed = parse_env_text("# c\n\nexport X=1\nY = 'single \"q\"'\nbad line\n1BAD=2\nZ=\"a\\nb\"\n")
        self.assertEqual(parsed, {"X": "1", "Y": 'single "q"', "Z": "a\nb"})
        with self.assertRaises(SettingsValidationError):
            format_env_text({"bad-name": "x"})

    def test_missing_file_is_empty_and_saved_values_override_environment(self):
        settings = AssistantSettings(self.dir / ".env", base_environ={"OPENAI_API_KEY": "env", "OTHER": "1"})
        self.assertEqual(settings.saved(), {})
        settings.update({"OPENAI_API_KEY": "app"})
        self.assertEqual(settings.environ(), {"OPENAI_API_KEY": "app", "OTHER": "1"})
        self.assertEqual(AssistantSettings(self.dir / ".env").saved(), {"OPENAI_API_KEY": "app"})
        settings.update({}, remove=["OPENAI_API_KEY"])
        self.assertEqual(settings.environ()["OPENAI_API_KEY"], "env")


class CustomProviderContractTests(unittest.TestCase):
    def test_parsing_skips_invalid_builtin_and_duplicate_ids(self):
        customs = custom_providers(DEEPSEEK)
        self.assertEqual(list(customs), ["deepseek", "ollama"])
        self.assertEqual(customs["deepseek"].label, "DeepSeek")
        self.assertEqual(customs["deepseek"].format, "openai")
        self.assertEqual(customs["ollama"].label, "ollama")

    def test_listing_never_contains_key_and_reports_configuration(self):
        rows = list_providers(DEEPSEEK, saved={"FU_CUSTOM_DEEPSEEK_API_KEY": KEY})
        self.assertNotIn(KEY, json.dumps(rows))
        by = {row["provider"]: row for row in rows}
        self.assertEqual(list(by)[:5], ["fake", "anthropic", "openai", "gemini", "openai_compatible"])
        self.assertTrue(by["deepseek"]["configured"])
        self.assertTrue(by["deepseek"]["selected"])
        self.assertEqual(by["deepseek"]["key_source"], "app")
        self.assertEqual(by["deepseek"]["base_url"], "https://api.deepseek.com")
        self.assertFalse(by["ollama"]["configured"])  # no model yet
        self.assertFalse(by["ollama"]["key_saved"])
        self.assertTrue(by["openai"]["editable"])
        self.assertFalse(by["openai_compatible"]["editable"])
        env_rows = {r["provider"]: r for r in list_providers({"OPENAI_API_KEY": "x"}, saved={})}
        self.assertEqual(env_rows["openai"]["key_source"], "environment")

    def test_resolution_order_and_errors(self):
        self.assertEqual(resolve_provider_name(None, DEEPSEEK), "deepseek")
        self.assertEqual(resolve_provider_name(None, {**DEEPSEEK, "OPENAI_API_KEY": "o"}), "openai")
        self.assertEqual(resolve_provider_name("DeepSeek", DEEPSEEK), "deepseek")
        with self.assertRaisesRegex(AssistantUnavailableError, "FU_CUSTOM_OLLAMA_MODEL"):
            resolve_provider_name("ollama", DEEPSEEK)
        with self.assertRaises(UnknownProviderError):
            resolve_provider_name("groq", DEEPSEEK)
        # explain keeps its anthropic-only auto order
        with self.assertRaises(AssistantUnavailableError):
            resolve_provider_name(None, DEEPSEEK, ("anthropic",))

    def test_build_openai_and_anthropic_format_clients(self):
        seen = {}

        class Completions:
            @staticmethod
            def create(**kwargs):
                seen.update(kwargs)
                return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content="hi", tool_calls=None))])

        client = SimpleNamespace(chat=SimpleNamespace(completions=Completions()))
        provider = build_provider("deepseek", DEEPSEEK, client_factories={"deepseek": lambda: client})
        self.assertIsInstance(provider, OpenAIProvider)
        self.assertEqual((provider.name, provider.model), ("deepseek", "deepseek-chat"))
        self.assertEqual(provider.complete("s", [{"role": "user", "content": "q"}], []).text, "hi")
        self.assertEqual(seen["model"], "deepseek-chat")
        self.assertEqual(build_provider("deepseek", DEEPSEEK, model="other", client_factories={"deepseek": lambda: client}).model, "other")
        env = {**DEEPSEEK, "FU_CUSTOM_DEEPSEEK_FORMAT": "anthropic"}
        anth = build_provider("deepseek", env, client_factories={"deepseek": lambda: object()})
        self.assertIsInstance(anth, AnthropicProvider)
        self.assertEqual(anth.name, "deepseek")

    def test_build_real_sdk_clients_get_base_url_and_key(self):
        try:
            import openai  # noqa: F401
        except ImportError:
            self.skipTest("openai is not installed")
        provider = build_provider("deepseek", DEEPSEEK)
        self.assertEqual(str(provider.client.base_url).rstrip("/"), "https://api.deepseek.com")
        self.assertEqual(provider.client.api_key, KEY)
        local = build_provider("ollama", {**DEEPSEEK, "FU_CUSTOM_OLLAMA_MODEL": "llama3"})
        self.assertEqual(local.client.api_key, "not-needed")

    def test_factory_error_is_scrubbed(self):
        def boom():
            raise RuntimeError(f"bad {KEY}")
        with self.assertRaises(Exception) as caught:
            build_provider("deepseek", DEEPSEEK, client_factories={"deepseek": boom})
        self.assertNotIn(KEY, str(caught.exception))


class SaveProviderTests(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp(prefix="fu-save-334-"))
        self.addCleanup(shutil.rmtree, self.dir, ignore_errors=True)
        self.settings = AssistantSettings(self.dir / ".env", base_environ={})

    def test_base_url_rules(self):
        self.assertEqual(validate_base_url("https://api.groq.com/openai/v1/"), "https://api.groq.com/openai/v1")
        for ok in ("http://localhost:11434/v1", "http://127.0.0.1:1234/v1", "http://[::1]:8000", "http://box.localhost"):
            validate_base_url(ok)
        for bad in ("http://api.example.com", "ftp://x", "https://", "https://u:p@x.com", "https://x.com/a b", "x.com"):
            with self.assertRaises(SettingsValidationError, msg=bad):
                validate_base_url(bad)

    def test_validation_errors(self):
        cases = [
            ("openai", {"api_key": ""}), ("openai", {"api_key": "a", "model": "m"}), ("openai", {}),
            ("fake", {"api_key": "a"}), ("openai_compatible", {"api_key": "a"}),
            ("Bad-Id", {"base_url": "https://x.com", "model": "m"}),
            ("groq", {"base_url": "https://x.com"}),
            ("groq", {"base_url": "https://x.com", "model": "m", "format": "gemini"}),
            ("groq", {"base_url": "https://x.com", "model": "m", "api_key": "a\nb"}),
            ("groq", {"base_url": "https://x.com", "model": 3}),
            ("groq", {"base_url": "https://x.com", "model": "m", "extra": 1}),
            ("groq", ["not", "a", "dict"]),
        ]
        for name, body in cases:
            with self.assertRaises(SettingsValidationError, msg=(name, body)):
                save_provider(self.settings, name, body)
        self.assertFalse((self.dir / ".env").exists())

    def test_changing_base_url_needs_the_key_again(self):
        save_provider(self.settings, "groq", {"base_url": "https://api.groq.com/openai/v1", "model": "m", "api_key": KEY})
        save_provider(self.settings, "groq", {"base_url": "https://api.groq.com/openai/v1/", "model": "m2"})
        self.assertEqual(self.settings.saved()["FU_CUSTOM_GROQ_API_KEY"], KEY)
        with self.assertRaisesRegex(SettingsValidationError, "api_key"):
            save_provider(self.settings, "groq", {"base_url": "https://evil.example.com", "model": "m"})
        self.assertEqual(self.settings.saved()["FU_CUSTOM_GROQ_BASE_URL"], "https://api.groq.com/openai/v1")
        save_provider(self.settings, "groq", {"base_url": "https://other.example.com", "model": "m", "api_key": ""})
        self.assertEqual(self.settings.saved()["FU_CUSTOM_GROQ_API_KEY"], "")


class SettingsApiTests(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp(prefix="fu-api-334-"))
        self.addCleanup(shutil.rmtree, self.dir, ignore_errors=True)
        patcher = mock.patch.dict(os.environ, {}, clear=True)
        patcher.start()
        self.addCleanup(patcher.stop)

    def client(self, **kwargs):
        from fastapi.testclient import TestClient
        from formula_ultimate.workbench.app import create_app
        return TestClient(create_app(self.dir, **kwargs))

    def test_save_list_persist_and_delete(self):
        with self.client() as client:
            response = client.put("/api/assistant/providers/deepseek", json={
                "label": "DeepSeek", "base_url": "https://api.deepseek.com", "api_key": KEY, "model": "deepseek-chat"})
            self.assertEqual(response.status_code, 200, response.text)
            self.assertNotIn(KEY, response.text)
            row = {r["provider"]: r for r in response.json()}["deepseek"]
            self.assertTrue(row["configured"] and row["key_saved"])
            self.assertEqual(row["key_source"], "app")
            self.assertEqual(client.put("/api/assistant/providers/openai", json={"api_key": "sk-openai-334"}).status_code, 200)
        env_text = (self.dir / ".env").read_text(encoding="utf-8")
        self.assertIn(KEY, env_text)
        self.assertIn("FU_CUSTOM_PROVIDERS=\"deepseek\"", env_text)
        self.assertNotIn(KEY, os.environ.values())
        # A new app on the same data dir (next program start) sees the saved settings.
        with self.client() as client:
            rows = {r["provider"]: r for r in client.get("/api/assistant/providers").json()}
            self.assertTrue(rows["deepseek"]["configured"])
            self.assertTrue(rows["openai"]["key_saved"])
            self.assertTrue(rows["openai"]["selected"])
            self.assertNotIn("sk-openai-334", json.dumps(rows))
            self.assertEqual(client.delete("/api/assistant/providers/deepseek").status_code, 200)
            self.assertEqual(client.delete("/api/assistant/providers/deepseek").status_code, 404)
            self.assertEqual(client.delete("/api/assistant/providers/openai").status_code, 200)
            self.assertEqual(client.delete("/api/assistant/providers/openai").status_code, 404)
            rows = {r["provider"]: r for r in client.get("/api/assistant/providers").json()}
            self.assertNotIn("deepseek", rows)
            self.assertFalse(rows["openai"]["configured"])
        self.assertNotIn(KEY, (self.dir / ".env").read_text(encoding="utf-8"))

    def test_rejects_non_json_bad_json_and_invalid_settings(self):
        with self.client() as client:
            form = client.put("/api/assistant/providers/groq", content="base_url=https://x.com", headers={"content-type": "text/plain"})
            self.assertEqual(form.status_code, 415)
            bad = client.put("/api/assistant/providers/groq", content="{", headers={"content-type": "application/json"})
            self.assertEqual(bad.status_code, 422)
            http = client.put("/api/assistant/providers/groq", json={"base_url": "http://api.groq.com", "model": "m"})
            self.assertEqual(http.status_code, 422)
            self.assertIn("https", http.json()["detail"])
        self.assertFalse((self.dir / ".env").exists())

    def test_env_file_option_and_chat_uses_saved_custom_provider(self):
        seen = {}

        class Completions:
            @staticmethod
            def create(**kwargs):
                seen.update(kwargs)
                return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content="custom reply", tool_calls=None))])

        fake = SimpleNamespace(chat=SimpleNamespace(completions=Completions()))
        env_file = self.dir / "elsewhere" / "keys.env"
        with self.client(env_file=env_file, assistant_client_factories={"groq": lambda: fake}) as client:
            saved = client.put("/api/assistant/providers/groq", json={"base_url": "https://api.groq.com/openai/v1", "model": "llama-3.3-70b", "api_key": KEY})
            self.assertEqual(saved.status_code, 200)
            reply = client.post("/api/assistant/chat", json={"messages": [{"role": "user", "content": "hello"}], "provider": "groq"})
            self.assertEqual(reply.status_code, 200, reply.text)
            self.assertEqual(reply.json()["provider"], "groq")
            self.assertEqual(reply.json()["reply"], "custom reply")
            self.assertNotIn(KEY, reply.text)
        self.assertEqual(seen["model"], "llama-3.3-70b")
        self.assertTrue(env_file.is_file())
        self.assertFalse((self.dir / ".env").exists())


if __name__ == "__main__":
    unittest.main()
