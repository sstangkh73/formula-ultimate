"""Assistant settings saved by the app in a ``.env`` file (Work 334).

Users type API keys and custom provider settings in the workbench; the server
writes them to ``<data_dir>/.env`` so they survive a restart. The effective
environment is the process environment with the saved values on top. Keys are
never returned by the API; only whether one is saved.
"""

from __future__ import annotations

import os
from pathlib import Path
import re
import tempfile
import threading
from typing import Any, Iterable, Mapping
from urllib.parse import urlsplit

from formula_ultimate.workbench.providers import (
    BUILTIN_KEY_ENV,
    CUSTOM_FORMATS,
    CUSTOM_LIST_ENV,
    PROVIDER_ORDER,
    custom_env_key,
    custom_providers,
    valid_custom_id,
)


ENV_HEADER = (
    "# Formula Ultimate Workbench assistant settings, written by the app.\n"
    "# Contains API keys in plain text: do not share or commit this file.\n"
)
_KEY_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}
CUSTOM_FIELDS = ("LABEL", "BASE_URL", "API_KEY", "MODEL", "FORMAT")


class SettingsValidationError(ValueError):
    """A settings request was malformed."""


class ProviderNotFoundError(KeyError):
    """A settings request named a provider that does not exist."""


def _unquote(raw: str) -> str:
    raw = raw.strip()
    if len(raw) >= 2 and raw[0] == raw[-1] == "'":
        return raw[1:-1]
    if len(raw) >= 2 and raw[0] == raw[-1] == '"':
        out, index, body = [], 0, raw[1:-1]
        while index < len(body):
            char = body[index]
            if char == "\\" and index + 1 < len(body):
                nxt = body[index + 1]
                out.append({"n": "\n", "t": "\t"}.get(nxt, nxt))
                index += 2
                continue
            out.append(char)
            index += 1
        return "".join(out)
    return raw


def parse_env_text(text: str) -> dict[str, str]:
    values: dict[str, str] = {}
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if stripped.startswith("export "):
            stripped = stripped[len("export "):].lstrip()
        key, sep, value = stripped.partition("=")
        key = key.strip()
        if not sep or not _KEY_RE.match(key):
            continue
        values[key] = _unquote(value)
    return values


def read_env_file(path: str | Path) -> dict[str, str]:
    file = Path(path)
    if not file.is_file():
        return {}
    return parse_env_text(file.read_text(encoding="utf-8-sig"))


def _quote(value: str) -> str:
    return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'


def format_env_text(values: Mapping[str, str]) -> str:
    lines = [ENV_HEADER]
    for key in sorted(values):
        if not _KEY_RE.match(key):
            raise SettingsValidationError(f"invalid environment variable name {key!r}")
        lines.append(f"{key}={_quote(values[key])}\n")
    return "".join(lines)


def write_env_file(path: str | Path, values: Mapping[str, str]) -> None:
    file = Path(path)
    file.parent.mkdir(parents=True, exist_ok=True)
    text = format_env_text(values)
    handle, temp = tempfile.mkstemp(prefix=".env.", suffix=".tmp", dir=file.parent)
    try:
        with os.fdopen(handle, "w", encoding="utf-8", newline="\n") as stream:
            stream.write(text)
        if os.name != "nt":
            os.chmod(temp, 0o600)
        os.replace(temp, file)
    except BaseException:
        try:
            os.unlink(temp)
        except OSError:
            pass
        raise


class AssistantSettings:
    """Saved assistant settings backed by one ``.env`` file."""

    def __init__(self, path: str | Path, base_environ: Mapping[str, str] | None = None) -> None:
        self.path = Path(path)
        self._base = base_environ
        self._lock = threading.Lock()
        self._values = read_env_file(self.path)

    def saved(self) -> dict[str, str]:
        with self._lock:
            return dict(self._values)

    def environ(self) -> dict[str, str]:
        base = os.environ if self._base is None else self._base
        merged = dict(base)
        with self._lock:
            merged.update(self._values)
        return merged

    def update(self, set_values: Mapping[str, str], remove: Iterable[str] = ()) -> None:
        with self._lock:
            new = dict(self._values)
            for key in remove:
                new.pop(key, None)
            new.update(set_values)
            write_env_file(self.path, new)
            self._values = new


def _text(body: Mapping[str, Any], field: str, *, max_len: int, required: bool, strip: bool = True) -> str | None:
    if field not in body or body[field] is None:
        if required:
            raise SettingsValidationError(f"{field}: is required")
        return None
    value = body[field]
    if not isinstance(value, str):
        raise SettingsValidationError(f"{field}: must be a string")
    if strip:
        value = value.strip()
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in value):
        raise SettingsValidationError(f"{field}: must not contain control characters or line breaks")
    if len(value) > max_len:
        raise SettingsValidationError(f"{field}: must be at most {max_len} characters")
    if required and not value:
        raise SettingsValidationError(f"{field}: must not be empty")
    return value


def validate_base_url(value: str) -> str:
    if any(ch.isspace() for ch in value):
        raise SettingsValidationError("base_url: must not contain spaces")
    parts = urlsplit(value)
    if parts.scheme not in {"http", "https"} or not parts.hostname:
        raise SettingsValidationError("base_url: must be an http:// or https:// URL with a host")
    if parts.username is not None or parts.password is not None:
        raise SettingsValidationError("base_url: must not contain a user name or password; use the api_key field")
    host = parts.hostname.lower()
    if parts.scheme == "http" and host not in _LOCAL_HOSTS and not host.endswith(".localhost"):
        raise SettingsValidationError(
            "base_url: plain http:// is allowed only for localhost, 127.0.0.1 or ::1; use https:// for remote hosts"
        )
    return value.rstrip("/")


def save_provider(settings: AssistantSettings, name: str, body: Any) -> None:
    """Save a built-in key or create/update a custom provider."""
    if not isinstance(body, dict):
        raise SettingsValidationError("body: must be a JSON object")
    name = (name or "").strip().lower()
    if name in BUILTIN_KEY_ENV:
        unknown = set(body) - {"api_key"}
        if unknown:
            raise SettingsValidationError(f"{name}: only api_key can be saved; unexpected {sorted(unknown)}")
        key = _text(body, "api_key", max_len=512, required=True)
        settings.update({BUILTIN_KEY_ENV[name]: key})
        return
    if name in PROVIDER_ORDER:
        raise SettingsValidationError(
            f"{name} cannot be configured in the app; add a custom provider instead"
        )
    if not valid_custom_id(name):
        raise SettingsValidationError(
            "name: use 1-32 characters: a lowercase letter first, then lowercase letters, digits or _"
        )
    unknown = set(body) - {"label", "base_url", "api_key", "model", "format"}
    if unknown:
        raise SettingsValidationError(f"unexpected fields {sorted(unknown)}")
    environ = settings.environ()
    existing = custom_providers(environ).get(name)
    base_url = validate_base_url(_text(body, "base_url", max_len=512, required=True))
    model = _text(body, "model", max_len=128, required=True)
    label = _text(body, "label", max_len=64, required=False) or (existing.label if existing else name)
    fmt = (_text(body, "format", max_len=16, required=False) or (existing.format if existing else "openai")).lower()
    if fmt not in CUSTOM_FORMATS:
        raise SettingsValidationError(f"format: use one of {', '.join(CUSTOM_FORMATS)}")
    api_key = _text(body, "api_key", max_len=512, required=False)
    if existing and existing.base_url.rstrip("/") != base_url and api_key is None:
        raise SettingsValidationError(
            "api_key: send the key again (or an empty string for no key) when changing base_url, "
            "so a saved key is never sent to a new host"
        )
    values = {
        custom_env_key(name, "LABEL"): label,
        custom_env_key(name, "BASE_URL"): base_url,
        custom_env_key(name, "MODEL"): model,
        custom_env_key(name, "FORMAT"): fmt,
    }
    if api_key is not None:
        values[custom_env_key(name, "API_KEY")] = api_key
    ids = list(custom_providers(environ))
    if name not in ids:
        ids.append(name)
    values[CUSTOM_LIST_ENV] = ",".join(ids)
    settings.update(values)


def delete_provider(settings: AssistantSettings, name: str) -> None:
    """Remove a custom provider, or the app-saved key of a built-in one."""
    name = (name or "").strip().lower()
    if name in BUILTIN_KEY_ENV:
        key = BUILTIN_KEY_ENV[name]
        if key not in settings.saved():
            raise ProviderNotFoundError(f"no key for {name} was saved in the app")
        settings.update({}, remove=[key])
        return
    ids = list(custom_providers(settings.environ()))
    if name not in ids:
        raise ProviderNotFoundError(f"unknown custom provider {name!r}")
    ids.remove(name)
    settings.update(
        {CUSTOM_LIST_ENV: ",".join(ids)},
        remove=[custom_env_key(name, field) for field in CUSTOM_FIELDS],
    )
