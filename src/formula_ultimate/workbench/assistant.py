"""Offline and Anthropic explanations for workbench runs."""

from __future__ import annotations

import json
import math
import os
from typing import Any, Mapping

from formula_ultimate.workbench.runs import ACTIVE_STATUSES
from formula_ultimate.workbench.studies import get_study


DEFAULT_ANTHROPIC_MODEL = "claude-sonnet-5-5"
PROVIDER_ENV = "FU_ASSISTANT_PROVIDER"
MODEL_ENV = "FU_ASSISTANT_MODEL"
API_KEY_ENV = "ANTHROPIC_API_KEY"
VALID_PROVIDERS = ("fake", "anthropic")
EVIDENCE_NOTE = (
    "Suggestions are untested until you run them. They are not model results; "
    "start a run with the suggested values to see what the Level-0 model actually gives."
)
SYSTEM_PROMPT = (
    "You explain Level-0 reduced-order vehicle simulation runs for STEM students; "
    "never claim physical validation; suggest at most 3 parameter changes inside the "
    "given bounds; reply with ONLY a JSON object "
    '{"text": str, "suggestions": [{"parameter": str, "value": number, "rationale": str}]}.'
)


class AssistantUnavailableError(RuntimeError):
    """No configured assistant provider is available."""


class AssistantProviderError(RuntimeError):
    """A configured assistant provider failed or returned invalid data."""


class RunNotFinishedError(RuntimeError):
    """An explanation was requested before a run reached a terminal state."""


def select_provider(environ: Mapping[str, str]) -> str:
    value = environ.get(PROVIDER_ENV, "").strip().lower()
    if value == "fake":
        return "fake"
    if value == "anthropic":
        if environ.get(API_KEY_ENV, "").strip():
            return "anthropic"
        raise AssistantUnavailableError(
            "the anthropic assistant provider needs ANTHROPIC_API_KEY in the environment"
        )
    if value == "":
        if environ.get(API_KEY_ENV, "").strip():
            return "anthropic"
        raise AssistantUnavailableError(
            "no assistant provider available: set ANTHROPIC_API_KEY to use the Anthropic "
            "provider, or FU_ASSISTANT_PROVIDER=fake for the offline rule-based provider"
        )
    raise AssistantUnavailableError(
        f"unknown {PROVIDER_ENV} value {value!r}; use one of fake, anthropic "
        "(anthropic needs ANTHROPIC_API_KEY)"
    )


def _json_safe_original(value: Any) -> Any:
    if isinstance(value, (dict, list, str, int, float, bool)) or value is None:
        return value
    return repr(value)


def check_suggestions(study, raw) -> tuple[list[dict], list[dict]]:
    if not isinstance(raw, list):
        return [], [{"suggestion": _json_safe_original(raw), "reason": "suggestions must be a list"}]
    accepted: list[dict] = []
    rejected: list[dict] = []
    accepted_names: set[str] = set()
    for item in raw:
        original = _json_safe_original(item)
        if not isinstance(item, dict):
            rejected.append({"suggestion": original, "reason": "suggestion must be an object"})
            continue
        name = item.get("parameter")
        if not isinstance(name, str):
            rejected.append({
                "suggestion": original,
                "reason": f"{name!r} is not a parameter of study {study.study_id}",
            })
            continue
        try:
            spec = study.parameter(name)
        except KeyError:
            rejected.append({
                "suggestion": original,
                "reason": f"{name!r} is not a parameter of study {study.study_id}",
            })
            continue
        value = item.get("value")
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            rejected.append({"suggestion": original, "reason": f"{name}: value must be a finite number"})
            continue
        if value < spec.minimum or value > spec.maximum:
            rejected.append({
                "suggestion": original,
                "reason": f"{name}: {value} lies outside the study bounds "
                          f"[{spec.minimum}, {spec.maximum}] {spec.unit}",
            })
            continue
        if name in accepted_names:
            rejected.append({"suggestion": original, "reason": f"{name}: suggested twice"})
            continue
        rationale = item.get("rationale")
        if not isinstance(rationale, str) or not rationale.strip():
            rejected.append({
                "suggestion": original,
                "reason": f"{name}: rationale must be a non-empty string",
            })
            continue
        accepted_names.add(name)
        accepted.append({
            "parameter": name,
            "value": float(value),
            "unit": spec.unit,
            "rationale": rationale.strip(),
        })
    return accepted, rejected


def fake_explain(study, run) -> dict:
    sentences = [
        "Offline rule-based assistant (not a language model).",
        f"Study: {study.title}; run: {run['run_id']}.",
        f"Status: {run['status']}; outcome: {run['outcome']}.",
    ]
    if run.get("error"):
        sentences.append(f"Error: {run['error']}.")
    for metric in study.metrics:
        value = run.get("metrics", {}).get(metric.name)
        formatted = "not available" if value is None else f"{value:.6g}"
        sentences.append(f"{metric.label}: {formatted} {metric.unit}.")
    sentences.append(f"Primary metric: {study.primary_metric}.")
    sentences.append(f"Claim level: {run['claim_level']}.")

    suggestions = []
    for spec in study.parameters[:2]:
        current = run["parameters"][spec.name]
        midpoint = (spec.minimum + spec.maximum) / 2
        step = 0.1 * (spec.maximum - spec.minimum)
        if abs(current - midpoint) <= 1e-12 * max(1, abs(midpoint)):
            continue
        value = current + step if current < midpoint else current - step
        if current < midpoint:
            value = min(value, midpoint)
        else:
            value = max(value, midpoint)
        suggestions.append({
            "parameter": spec.name,
            "value": value,
            "rationale": (
                f"Fixed offline rule: move {spec.label} 10 % of its range toward the "
                "middle of its bounds to probe sensitivity; untested until run."
            ),
        })
    return {"text": " ".join(sentences), "suggestions": suggestions}


def _reply_text(response: Any) -> str:
    blocks = getattr(response, "content", [])
    return "".join(getattr(block, "text", "") for block in blocks if getattr(block, "type", None) == "text")


def anthropic_explain(study, run, *, model, client) -> dict:
    user_data = {
        "study": study.to_dict(),
        "run": {k: run.get(k) for k in (
            "run_id", "study_id", "status", "outcome", "parameters", "seed",
            "metrics", "claim_level", "error",
        )},
    }
    user_prompt = "Explain this workbench run and propose bounded suggestions:\n" + json.dumps(
        user_data, indent=2, sort_keys=True
    )
    try:
        response = client.messages.create(
            model=model,
            max_tokens=1500,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_prompt}],
        )
    except Exception as exc:  # noqa: BLE001 - provider failures become HTTP 502
        raise AssistantProviderError(f"anthropic request failed: {type(exc).__name__}: {exc}") from exc
    text = _reply_text(response).strip()
    if text.startswith("```") and text.endswith("```"):
        lines = text.splitlines()
        text = "\n".join(lines[1:-1]).strip()
    start, end = text.find("{"), text.rfind("}")
    if not text or start < 0 or end < start:
        raise AssistantProviderError("anthropic reply was not the expected JSON object: no JSON object")
    try:
        result = json.loads(text[start:end + 1])
    except (TypeError, ValueError) as exc:
        raise AssistantProviderError(
            f"anthropic reply was not the expected JSON object: invalid JSON ({type(exc).__name__})"
        ) from exc
    if not isinstance(result, dict):
        raise AssistantProviderError("anthropic reply was not the expected JSON object: result was not an object")
    if not isinstance(result.get("text"), str) or not result["text"].strip():
        raise AssistantProviderError("anthropic reply was not the expected JSON object: text was empty or missing")
    result.setdefault("suggestions", [])
    return result


def _default_client():
    try:
        import anthropic
    except ImportError as exc:
        raise AssistantUnavailableError(
            "the anthropic package is not installed; install the workbench extra to use "
            "the anthropic provider (ANTHROPIC_API_KEY is set)"
        ) from exc
    return anthropic.Anthropic()


def explain_run(run, *, environ=None, client_factory=None) -> dict:
    environ = os.environ if environ is None else environ
    if run["status"] in ACTIVE_STATUSES:
        raise RunNotFinishedError(f"run {run['run_id']} is {run['status']}; wait until it finishes")
    study = get_study(run["study_id"])
    provider = select_provider(environ)
    if provider == "fake":
        model = None
        reply = fake_explain(study, run)
    else:
        model = environ.get(MODEL_ENV, "").strip() or DEFAULT_ANTHROPIC_MODEL
        try:
            client = client_factory() if client_factory else _default_client()
        except AssistantUnavailableError:
            raise
        except Exception as exc:  # noqa: BLE001 - client setup failures become HTTP 502
            raise AssistantProviderError(
                f"anthropic client could not be created: {type(exc).__name__}: {exc}"
            ) from exc
        reply = anthropic_explain(study, run, model=model, client=client)
    suggestions, rejected = check_suggestions(study, reply.get("suggestions", []))
    return {
        "provider": provider,
        "model": model,
        "run_id": run["run_id"],
        "study_id": run["study_id"],
        "text": reply["text"],
        "suggestions": suggestions,
        "rejected_suggestions": rejected,
        "evidence_note": EVIDENCE_NOTE,
        "claim_level": study.claim_level,
    }
