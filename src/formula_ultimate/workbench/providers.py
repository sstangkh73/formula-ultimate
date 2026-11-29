"""Provider-neutral assistant adapters for the workbench."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
import json
import re
from typing import Any, Mapping


class AssistantUnavailableError(RuntimeError):
    """No configured assistant provider is available."""


class AssistantProviderError(RuntimeError):
    """A configured assistant provider failed or returned invalid data."""


class UnknownProviderError(ValueError):
    """A request named a provider that is not supported."""


PROVIDER_ORDER = ("fake", "anthropic", "openai", "gemini", "openai_compatible")
AUTO_ORDER = ("anthropic", "openai", "gemini", "openai_compatible")


@dataclass(frozen=True)
class ProviderInfo:
    name: str
    label: str
    key_env: tuple[str, ...]
    default_model: str


PROVIDERS = {
    "fake": ProviderInfo("fake", "Offline rule-based", (), "fake-rule-based"),
    "anthropic": ProviderInfo("anthropic", "Anthropic", ("ANTHROPIC_API_KEY",), "claude-sonnet-5-5"),
    "openai": ProviderInfo("openai", "OpenAI", ("OPENAI_API_KEY",), "gpt-5"),
    "gemini": ProviderInfo("gemini", "Google Gemini", ("GEMINI_API_KEY", "GOOGLE_API_KEY"), "gemini-2.5-flash"),
    "openai_compatible": ProviderInfo("openai_compatible", "OpenAI-compatible", ("FU_ASSISTANT_API_KEY",), ""),
}

ALL_KEY_HINT = (
    "set ANTHROPIC_API_KEY (anthropic), OPENAI_API_KEY (openai), "
    "GEMINI_API_KEY or GOOGLE_API_KEY (gemini), or FU_ASSISTANT_BASE_URL with optional "
    "FU_ASSISTANT_API_KEY (openai_compatible), or add a custom provider with a base URL "
    "under Providers & API keys in the AI chat panel; FU_ASSISTANT_PROVIDER=fake gives the "
    "offline rule-based provider"
)

# Keys the app may save for built-in vendors (Work 334).
BUILTIN_KEY_ENV = {"anthropic": "ANTHROPIC_API_KEY", "openai": "OPENAI_API_KEY", "gemini": "GEMINI_API_KEY"}

# Named custom providers that need a base URL (Work 334):
# FU_CUSTOM_PROVIDERS=id1,id2 and FU_CUSTOM_<ID>_{LABEL,BASE_URL,API_KEY,MODEL,FORMAT}.
CUSTOM_LIST_ENV = "FU_CUSTOM_PROVIDERS"
CUSTOM_FORMATS = ("openai", "anthropic")
_CUSTOM_ID_RE = re.compile(r"^[a-z][a-z0-9_]{0,31}$")


@dataclass(frozen=True)
class CustomProvider:
    id: str
    label: str
    base_url: str
    api_key: str
    model: str
    format: str


def valid_custom_id(name: str) -> bool:
    return bool(_CUSTOM_ID_RE.match(name)) and name not in PROVIDERS


def custom_env_key(name: str, field: str) -> str:
    return f"FU_CUSTOM_{name.upper()}_{field}"


def custom_providers(environ: Mapping[str, str]) -> dict[str, CustomProvider]:
    result: dict[str, CustomProvider] = {}
    for raw in environ.get(CUSTOM_LIST_ENV, "").split(","):
        name = raw.strip().lower()
        if not valid_custom_id(name) or name in result:
            continue

        def get(field: str) -> str:
            return environ.get(custom_env_key(name, field), "").strip()

        fmt = get("FORMAT").lower() or "openai"
        result[name] = CustomProvider(name, get("LABEL") or name, get("BASE_URL"), get("API_KEY"), get("MODEL"), fmt)
    return result


def known_names(environ: Mapping[str, str]) -> tuple[str, ...]:
    return PROVIDER_ORDER + tuple(custom_providers(environ))


def is_configured(name: str, environ: Mapping[str, str]) -> bool:
    if name == "fake":
        return True
    if name not in PROVIDERS:
        custom = custom_providers(environ).get(name)
        return bool(custom and custom.base_url and custom.model and custom.format in CUSTOM_FORMATS)
    info = PROVIDERS[name]
    if any(environ.get(key, "").strip() for key in info.key_env):
        return True
    return name == "openai_compatible" and bool(environ.get("FU_ASSISTANT_BASE_URL", "").strip())


def _valid_names(environ: Mapping[str, str]) -> str:
    return ", ".join(known_names(environ))


def _unavailable(name: str, environ: Mapping[str, str]) -> AssistantUnavailableError:
    if name not in PROVIDERS:
        custom = custom_providers(environ)[name]
        missing = []
        if not custom.base_url:
            missing.append(custom_env_key(name, "BASE_URL"))
        if not custom.model:
            missing.append(custom_env_key(name, "MODEL"))
        if custom.format not in CUSTOM_FORMATS:
            missing.append(f"{custom_env_key(name, 'FORMAT')} set to one of {', '.join(CUSTOM_FORMATS)}")
        return AssistantUnavailableError(
            f"the custom provider {name} needs {' and '.join(missing)}; edit it under Providers & API keys"
        )
    info = PROVIDERS[name]
    required = " or ".join(info.key_env)
    if name == "openai_compatible":
        required = "FU_ASSISTANT_BASE_URL (and optionally FU_ASSISTANT_API_KEY)"
    return AssistantUnavailableError(
        f"the {name} assistant provider needs {required} in the environment; {ALL_KEY_HINT}"
    )


def resolve_provider_name(
    requested: str | None, environ: Mapping[str, str], auto_order: tuple[str, ...] | None = None
) -> str:
    if auto_order is None:
        auto_order = AUTO_ORDER + tuple(custom_providers(environ))
    value = requested.strip().lower() if requested is not None and requested.strip() else ""
    from_environment = False
    if not value:
        value = environ.get("FU_ASSISTANT_PROVIDER", "").strip().lower()
        from_environment = bool(value)
    if value:
        if value not in known_names(environ):
            if from_environment:
                raise AssistantUnavailableError(
                    f"unknown FU_ASSISTANT_PROVIDER value {value!r}; use one of {_valid_names(environ)}; {ALL_KEY_HINT}"
                )
            raise UnknownProviderError(f"unknown assistant provider {value!r}; use one of {_valid_names(environ)}")
        if not is_configured(value, environ):
            raise _unavailable(value, environ)
        return value
    for name in auto_order:
        if is_configured(name, environ):
            return name
    raise AssistantUnavailableError("no assistant provider available: " + ALL_KEY_HINT)


def _key_source(keys: list[str], environ: Mapping[str, str], saved: Mapping[str, str] | None) -> str | None:
    if saved is not None and any(saved.get(key, "").strip() for key in keys):
        return "app"
    if any(environ.get(key, "").strip() for key in keys):
        return "environment"
    return None


def list_providers(environ: Mapping[str, str], saved: Mapping[str, str] | None = None) -> list[dict]:
    """Provider rows for the UI. Never includes key values."""
    try:
        selected = resolve_provider_name(None, environ)
    except AssistantUnavailableError:
        selected = None
    rows = []
    for name in PROVIDER_ORDER:
        info = PROVIDERS[name]
        row = {
            "provider": info.name,
            "label": info.label,
            "configured": is_configured(name, environ),
            "default_model": info.default_model,
            "key_env": list(info.key_env),
            "selected": name == selected,
        }
        if name == "openai_compatible":
            row["base_url_env"] = "FU_ASSISTANT_BASE_URL"
        if name == selected and environ.get("FU_ASSISTANT_MODEL", "").strip():
            row["default_model"] = environ["FU_ASSISTANT_MODEL"].strip()
        row["key_source"] = _key_source(list(info.key_env), environ, saved)
        row["key_saved"] = row["key_source"] is not None
        row["editable"] = name in BUILTIN_KEY_ENV
        rows.append(row)
    for name, custom in custom_providers(environ).items():
        key_env = custom_env_key(name, "API_KEY")
        source = _key_source([key_env], environ, saved)
        rows.append({
            "provider": name,
            "label": custom.label,
            "configured": is_configured(name, environ),
            "default_model": custom.model,
            "key_env": [key_env],
            "selected": name == selected,
            "custom": True,
            "editable": True,
            "base_url": custom.base_url,
            "format": custom.format,
            "key_source": source,
            "key_saved": source is not None,
        })
    return rows


@dataclass(frozen=True)
class ToolSpec:
    name: str
    description: str
    input_schema: dict


@dataclass(frozen=True)
class ToolCall:
    id: str
    name: str
    arguments: dict
    error: str | None = None


@dataclass(frozen=True)
class ProviderReply:
    text: str
    tool_calls: list[ToolCall]


def _scrub(text: str, secrets: tuple[str, ...]) -> str:
    for secret in secrets:
        if secret:
            text = text.replace(secret, "***")
    return text


def _provider_error(name: str, exc: Exception, secrets: tuple[str, ...]) -> AssistantProviderError:
    return AssistantProviderError(f"{name} request failed: {type(exc).__name__}: {_scrub(str(exc), secrets)}")


def _tool_dicts(tools: list[ToolSpec]) -> list[dict]:
    return [{"name": t.name, "description": t.description, "input_schema": t.input_schema} for t in tools]


class AssistantProvider(ABC):
    name: str
    model: str

    @abstractmethod
    def complete(self, system: str, messages: list[dict], tools: list[ToolSpec], max_tokens: int = 2000) -> ProviderReply:
        raise NotImplementedError


class FakeProvider(AssistantProvider):
    name = "fake"
    model = "fake-rule-based"

    def complete(self, system: str, messages: list[dict], tools: list[ToolSpec], max_tokens: int = 2000) -> ProviderReply:
        if not tools:
            return ProviderReply("Tools are disabled for this request.", [])
        from formula_ultimate.workbench.studies import list_studies
        import re
        last_user = max((i for i, m in enumerate(messages) if m.get("role") == "user"), default=-1)
        user = str(messages[last_user].get("content", "")) if last_user >= 0 else ""
        ids = [study.study_id for study in list_studies()]
        study_id = next((item for item in ids if re.search(rf"\b{re.escape(item)}\b", user)), None)
        # Only this turn's tool results count; earlier turns belong to earlier questions.
        tool_messages = [m for m in messages[last_user + 1:] if m.get("role") == "tool"]
        if not tool_messages:
            if study_id:
                return ProviderReply("", [ToolCall("fake-1", "start_run", {"study_id": study_id})])
            return ProviderReply("", [ToolCall("fake-1", "list_studies", {})])
        try:
            parsed = json.loads(tool_messages[-1]["content"])
        except (TypeError, ValueError):
            parsed = {"error": tool_messages[-1]["content"]}
        if "error" in parsed:
            return ProviderReply(str(parsed["error"]), [])
        data = parsed.get("result", {}).get("data", {})
        previous = tool_messages[-1].get("name")
        if previous == "start_run":
            return ProviderReply("", [ToolCall("fake-2", "wait_for_run", {"run_id": data.get("run_id")})])
        if previous == "wait_for_run":
            if data.get("status") not in {"completed"}:
                return ProviderReply(f"Run {data.get('run_id')} is {data.get('status')}: {data.get('error')}", [])
            metric = data.get("primary_metric")
            value = data.get("metrics", {}).get(metric)
            from formula_ultimate.workbench.studies import get_study
            try:
                unit = get_study(data.get("study_id")).metric(metric).unit
            except (KeyError, AttributeError):
                unit = ""
            suffix = f" {unit}" if unit else ""
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                return ProviderReply(f"Run {data.get('run_id')} completed but reported no value for {metric}. Level-0 reduced-order result, not physically validated.", [])
            return ProviderReply(f"Run {data.get('run_id')} completed: {metric}={repr(float(value))}{suffix}. Level-0 reduced-order result, not physically validated.", [])
        studies = list_studies()
        return ProviderReply("Studies: " + ", ".join(f"{s.study_id} ({s.title})" for s in studies), [])


def _anthropic_messages(messages: list[dict]) -> list[dict]:
    result = []
    index = 0
    while index < len(messages):
        message = messages[index]
        if message["role"] == "tool":
            contents = []
            while index < len(messages) and messages[index]["role"] == "tool":
                item = messages[index]
                contents.append({"type": "tool_result", "tool_use_id": item["tool_call_id"], "content": item["content"]})
                index += 1
            result.append({"role": "user", "content": contents})
            continue
        if message["role"] == "assistant" and message.get("tool_calls"):
            content = []
            if message.get("content"):
                content.append({"type": "text", "text": message["content"]})
            content.extend({"type": "tool_use", "id": call.id, "name": call.name, "input": call.arguments} for call in message["tool_calls"])
            result.append({"role": "assistant", "content": content})
        else:
            result.append({"role": message["role"], "content": str(message.get("content", ""))})
        index += 1
    return result


class AnthropicProvider(AssistantProvider):
    def __init__(self, model: str, client: Any, secrets: tuple[str, ...] = (), name: str = "anthropic"):
        self.model, self.client, self.secrets, self.name = model, client, secrets, name

    def complete(self, system, messages, tools, max_tokens=2000):
        kwargs = {"model": self.model, "max_tokens": max_tokens, "system": system, "messages": _anthropic_messages(messages)}
        if tools:
            kwargs["tools"] = _tool_dicts(tools)
        try:
            response = self.client.messages.create(**kwargs)
            text, calls = [], []
            for block in getattr(response, "content", []):
                if getattr(block, "type", None) == "text":
                    text.append(getattr(block, "text", ""))
                elif getattr(block, "type", None) == "tool_use":
                    args = getattr(block, "input", {})
                    if isinstance(args, dict):
                        calls.append(ToolCall(getattr(block, "id", ""), getattr(block, "name", ""), args))
                    else:
                        calls.append(ToolCall(getattr(block, "id", ""), getattr(block, "name", ""), {}, "arguments were not a JSON object"))
            return ProviderReply("".join(text), calls)
        except AssistantProviderError:
            raise
        except Exception as exc:
            raise _provider_error(self.name, exc, self.secrets) from exc


def _openai_messages(system: str, messages: list[dict]) -> list[dict]:
    result = [{"role": "system", "content": system}]
    for message in messages:
        if message["role"] == "assistant" and message.get("tool_calls"):
            result.append({"role": "assistant", "content": message.get("content") or None, "tool_calls": [
                {"id": call.id, "type": "function", "function": {"name": call.name, "arguments": json.dumps(call.arguments)}}
                for call in message["tool_calls"]
            ]})
        elif message["role"] == "tool":
            result.append({"role": "tool", "tool_call_id": message["tool_call_id"], "content": message["content"]})
        else:
            result.append({"role": message["role"], "content": str(message.get("content", ""))})
    return result


class OpenAIProvider(AssistantProvider):
    def __init__(self, model: str, client: Any, name: str = "openai", secrets: tuple[str, ...] = ()):
        self.model, self.client, self.name, self.secrets = model, client, name, secrets

    def complete(self, system, messages, tools, max_tokens=2000):
        kwargs = {"model": self.model, "max_completion_tokens": max_tokens, "messages": _openai_messages(system, messages)}
        if tools:
            kwargs["tools"] = [{"type": "function", "function": {"name": t.name, "description": t.description, "parameters": t.input_schema}} for t in tools]
        try:
            message = self.client.chat.completions.create(**kwargs).choices[0].message
            calls = []
            for call in getattr(message, "tool_calls", None) or []:
                raw = getattr(getattr(call, "function", None), "arguments", "")
                try:
                    args = json.loads(raw)
                    if not isinstance(args, dict):
                        raise ValueError
                    error = None
                except (TypeError, ValueError, json.JSONDecodeError):
                    args, error = {}, "arguments were not a JSON object"
                calls.append(ToolCall(call.id, call.function.name, args, error))
            return ProviderReply(getattr(message, "content", None) or "", calls)
        except AssistantProviderError:
            raise
        except Exception as exc:
            raise _provider_error(self.name, exc, self.secrets) from exc


def gemini_schema(schema: dict) -> dict:
    allowed = {"type", "description", "properties", "required", "items", "enum", "minimum", "maximum", "format", "nullable"}
    result = {}
    for key, value in schema.items():
        if key not in allowed:
            continue
        if key == "properties" and isinstance(value, dict):
            result[key] = {name: gemini_schema(child) for name, child in value.items() if isinstance(child, dict)}
        elif key == "items" and isinstance(value, dict):
            result[key] = gemini_schema(value)
        else:
            result[key] = value
    return result


class GeminiProvider(AssistantProvider):
    name = "gemini"

    def __init__(self, model, api_key, http_client=None, base_url="https://generativelanguage.googleapis.com/v1beta", secrets=()):
        self.model, self.api_key, self.http_client, self.base_url, self.secrets = model, api_key, http_client, base_url.rstrip("/"), secrets or (api_key,)

    def complete(self, system, messages, tools, max_tokens=2000):
        import httpx
        contents = []
        index = 0
        while index < len(messages):
            message = messages[index]
            if message["role"] == "tool":
                parts = []
                while index < len(messages) and messages[index]["role"] == "tool":
                    item = messages[index]
                    try:
                        parsed = json.loads(item["content"])
                    except (TypeError, ValueError):
                        parsed = item["content"]
                    parts.append({"functionResponse": {"name": item["name"], "response": {"result": parsed}}})
                    index += 1
                contents.append({"role": "user", "parts": parts})
                continue
            parts = []
            if message.get("content"):
                parts.append({"text": message["content"]})
            if message["role"] == "assistant":
                parts.extend({"functionCall": {"name": c.name, "args": c.arguments}} for c in message.get("tool_calls", []))
            contents.append({"role": "model" if message["role"] == "assistant" else "user", "parts": parts})
            index += 1
        body = {"systemInstruction": {"parts": [{"text": system}]}, "contents": contents, "generationConfig": {"maxOutputTokens": max_tokens}}
        if tools:
            body["tools"] = [{"functionDeclarations": [{"name": t.name, "description": t.description, "parameters": gemini_schema(t.input_schema)} for t in tools]}]
        client = self.http_client or httpx.Client()
        try:
            response = client.post(f"{self.base_url}/models/{self.model}:generateContent", headers={"x-goog-api-key": self.api_key}, json=body, timeout=120)
            if response.status_code < 200 or response.status_code >= 300:
                raise AssistantProviderError(f"{self.name} request failed: HTTP {response.status_code}: {_scrub(response.text[:300], self.secrets)}")
            data = response.json()
            candidates = data.get("candidates") or []
            if not candidates:
                raise AssistantProviderError(f"{self.name} request failed: missing candidates")
            text, calls = [], []
            for i, part in enumerate(candidates[0].get("content", {}).get("parts", [])):
                if "text" in part:
                    text.append(part["text"])
                if "functionCall" in part:
                    call = part["functionCall"]
                    args = call.get("args", {})
                    if isinstance(args, dict):
                        calls.append(ToolCall(f"gemini-{i}", call.get("name", ""), args))
                    else:
                        calls.append(ToolCall(f"gemini-{i}", call.get("name", ""), {}, "arguments were not a JSON object"))
            return ProviderReply("".join(text), calls)
        except AssistantProviderError:
            raise
        except Exception as exc:
            raise _provider_error(self.name, exc, self.secrets) from exc
        finally:
            if self.http_client is None:
                client.close()


def _build_custom(custom: CustomProvider, environ, model, factories):
    selected_model = (model or "").strip() or custom.model or environ.get("FU_ASSISTANT_MODEL", "").strip()
    if not selected_model:
        raise AssistantUnavailableError(f"the custom provider {custom.id} needs a model; edit it under Providers & API keys")
    key = custom.api_key
    try:
        if custom.id in factories:
            client = factories[custom.id]()
        else:
            package = "anthropic" if custom.format == "anthropic" else "openai"
            try:
                module = __import__(package)
            except ImportError as exc:
                raise AssistantUnavailableError(
                    f"the {package} package is not installed; install the workbench extra to use {custom.id}"
                ) from exc
            cls = module.Anthropic if package == "anthropic" else module.OpenAI
            client = cls(api_key=key or "not-needed", base_url=custom.base_url)
    except AssistantUnavailableError:
        raise
    except Exception as exc:
        raise AssistantProviderError(f"{custom.id} client could not be created: {_scrub(str(exc), (key,))}") from exc
    if custom.format == "anthropic":
        return AnthropicProvider(selected_model, client, (key,), name=custom.id)
    return OpenAIProvider(selected_model, client, custom.id, (key,))


def build_provider(name, environ, *, model=None, client_factories=None, http_client=None):
    resolved = resolve_provider_name(name, environ)
    if resolved not in PROVIDERS:
        return _build_custom(custom_providers(environ)[resolved], environ, model, client_factories or {})
    info = PROVIDERS[resolved]
    selected_model = (model or "").strip() or environ.get("FU_ASSISTANT_MODEL", "").strip() or info.default_model
    if resolved == "fake":
        return FakeProvider()
    if resolved == "openai_compatible" and not environ.get("FU_ASSISTANT_BASE_URL", "").strip():
        raise AssistantUnavailableError("openai_compatible needs FU_ASSISTANT_BASE_URL; " + ALL_KEY_HINT)
    if not selected_model:
        raise AssistantUnavailableError("openai_compatible needs FU_ASSISTANT_MODEL; " + ALL_KEY_HINT)
    factories = client_factories or {}
    try:
        if resolved == "anthropic":
            key = environ.get("ANTHROPIC_API_KEY", "")
            if "anthropic" in factories:
                client = factories["anthropic"]()
            else:
                try:
                    import anthropic
                except ImportError as exc:
                    raise AssistantUnavailableError("the anthropic package is not installed; install the workbench extra; " + ALL_KEY_HINT) from exc
                client = anthropic.Anthropic(api_key=key)
            return AnthropicProvider(selected_model, client, (key,))
        if resolved in {"openai", "openai_compatible"}:
            key = environ.get("OPENAI_API_KEY", "") if resolved == "openai" else environ.get("FU_ASSISTANT_API_KEY", "")
            if resolved in factories:
                client = factories[resolved]()
            else:
                try:
                    import openai
                except ImportError as exc:
                    raise AssistantUnavailableError("the openai package is not installed; install the workbench extra; " + ALL_KEY_HINT) from exc
                kwargs = {"api_key": key or "not-needed"}
                if resolved == "openai_compatible":
                    kwargs["base_url"] = environ["FU_ASSISTANT_BASE_URL"].strip()
                client = openai.OpenAI(**kwargs)
            return OpenAIProvider(selected_model, client, resolved, (key,))
        key = environ.get("GEMINI_API_KEY", "").strip() or environ.get("GOOGLE_API_KEY", "").strip()
        return GeminiProvider(selected_model, key, http_client=http_client, secrets=(key,))
    except AssistantUnavailableError:
        raise
    except Exception as exc:
        raise AssistantProviderError(f"{resolved} client could not be created: {_scrub(str(exc), tuple(v for k, v in environ.items() if k in PROVIDERS[resolved].key_env))}") from exc
