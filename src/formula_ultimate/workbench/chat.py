"""Bounded provider-neutral assistant chat loop."""

from __future__ import annotations

import json
import os
from typing import Any, Mapping

from formula_ultimate.workbench import CLAIM_LEVEL
from formula_ultimate.workbench.providers import (
    ToolSpec, build_provider,
)
from formula_ultimate.workbench.tools import ToolContext, execute_tool


SYSTEM_PROMPT = (
    "You drive a Level-0 reduced-order vehicle simulation workbench for STEM students through tools. "
    "Use tools for numbers rather than guessing, never claim physical validation, and keep runs few."
)


LIMIT_REPLY = "Tool limit reached; no further tool calls are available for this request."


class ChatValidationError(ValueError):
    def __init__(self, field: str, message: str):
        super().__init__(f"{field}: {message}")
        self.field = field


def _validate(messages: Any, max_tool_calls: Any, max_runs: Any) -> None:
    if not isinstance(messages, list) or not messages or any(
        not isinstance(m, dict) or m.get("role") not in {"user", "assistant"} or not isinstance(m.get("content"), str)
        for m in messages
    ) or messages[-1].get("role") != "user":
        raise ChatValidationError("messages", "must be a non-empty list of user/assistant messages ending with user")
    for field, value, high in (("max_tool_calls", max_tool_calls, 12), ("max_runs", max_runs, 50)):
        if isinstance(value, bool) or not isinstance(value, int) or not 0 <= value <= high:
            raise ChatValidationError(field, f"must be an integer from 0 to {high}")


RUN_STARTING_TOOLS = {"start_run", "start_sweep", "start_optimization"}


def _started_ids(value: Any) -> list[str]:
    """Run ids inside the result of a run-starting tool (not of read tools)."""
    ids: list[str] = []
    if isinstance(value, dict):
        for key, item in value.items():
            if key == "run_id" and isinstance(item, str):
                ids.append(item)
            else:
                ids.extend(_started_ids(item))
    elif isinstance(value, list):
        for item in value:
            ids.extend(_started_ids(item))
    return ids


def run_chat(app: Any, messages: Any, *, provider=None, model=None, max_tool_calls=12, max_runs=50,
             environ: Mapping[str, str] | None = None, client_factories=None, http_client=None) -> dict:
    _validate(messages, max_tool_calls, max_runs)
    env = os.environ if environ is None else environ
    selected = build_provider(provider, env, model=model, client_factories=client_factories, http_client=http_client)
    tools = app.state.assistant_tools
    specs = [ToolSpec(t.name, t.description, t.input_schema) for t in tools]
    by_name = {t.name: t for t in tools}
    ctx = ToolContext(app, max_runs=max_runs)
    convo = [dict(item) for item in messages]
    calls_out: list[dict] = []
    run_ids: list[str] = []
    rounds = 0
    # Once a tool has run, the tool list stays in every request: Anthropic rejects
    # tool_use history without tool definitions. Calls past the limit are ignored.
    while rounds < max_tool_calls + 2:
        limit_reached = len(calls_out) >= max_tool_calls
        available = specs if (not limit_reached or calls_out) else []
        reply = selected.complete(SYSTEM_PROMPT, convo, available)
        rounds += 1
        if not reply.tool_calls or limit_reached:
            text = reply.text or LIMIT_REPLY
            return _response(selected, text, calls_out, run_ids, max_tool_calls, max_runs)
        executed = reply.tool_calls[: max_tool_calls - len(calls_out)]
        # Only executed calls enter the history: OpenAI needs a tool reply per call id.
        convo.append({"role": "assistant", "content": reply.text, "tool_calls": executed})
        for call in executed:
            result = {"error": call.error} if call.error else execute_tool(ctx, by_name, call.name, call.arguments)
            calls_out.append({"id": call.id, "name": call.name, "arguments": call.arguments, **result})
            if "result" in result and call.name in RUN_STARTING_TOOLS:
                run_ids.extend(_started_ids(result["result"].get("data")))
            convo.append({"role": "tool", "tool_call_id": call.id, "name": call.name,
                          "content": json.dumps(result, default=str)})
    return _response(selected, LIMIT_REPLY, calls_out, run_ids, max_tool_calls, max_runs)


def _response(selected, text: str, calls_out: list[dict], run_ids: list[str], max_tool_calls: int, max_runs: int) -> dict:
    return {"provider": selected.name, "model": selected.model, "reply": text,
            "claim_level": CLAIM_LEVEL, "tool_calls": calls_out,
            "runs_started": list(dict.fromkeys(run_ids)),
            "limits": {"max_tool_calls": max_tool_calls, "max_runs": max_runs}}
