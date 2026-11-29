"""Tool registry backed directly by the workbench HTTP route functions."""

from __future__ import annotations

from dataclasses import dataclass
import base64
import hashlib
import math
from typing import Any, Callable

from fastapi import HTTPException
from fastapi.routing import APIRoute

from formula_ultimate.workbench import CLAIM_LEVEL
from formula_ultimate.workbench.vehicles import BuiltinVehicleError, VehicleValidationError


@dataclass(frozen=True)
class Tool:
    name: str
    description: str
    input_schema: dict
    api: tuple[str, ...]
    handler: Callable[["ToolContext", dict], Any]
    run_cost: Callable[[dict], int] = lambda _arguments: 0


@dataclass
class ToolContext:
    app: Any
    max_runs: int = 50
    runs_started: int = 0


def _route(app: Any, api: str) -> APIRoute:
    method, path = api.split(" ", 1)
    for route in app.routes:
        if isinstance(route, APIRoute) and route.path == path and method in route.methods:
            return route
    raise RuntimeError(f"assistant tool route does not exist: {api}")


def call_route(app: Any, api: str, **kwargs: Any) -> Any:
    route = _route(app, api)
    return route.endpoint(**kwargs)


def _schema(properties: dict, required: list[str] | None = None) -> dict:
    return {
        "type": "object", "properties": properties,
        "required": required or [], "additionalProperties": False,
    }


def _string(name: str) -> dict:
    return {"type": "string", "description": name}


def _handler(api: str, body: bool = False, query: bool = False, path: tuple[str, ...] = ()):
    def make(_ctx: ToolContext, arguments: dict) -> Any:
        kwargs = {key: arguments[key] for key in path if key in arguments}
        if body:
            kwargs["body"] = arguments
        if query:
            kwargs["run_ids"] = ",".join(arguments.get("run_ids", []))
        return call_route(_ctx.app, api, **kwargs)
    return make


def _wait(ctx: ToolContext, arguments: dict) -> dict:
    run_id = arguments["run_id"]
    timeout = arguments.get("timeout_s", 120.0)
    timeout = min(max(float(timeout), 1.0e-9), 300.0)
    try:
        return ctx.app.state.runs.wait(run_id, timeout)
    except KeyError:
        raise HTTPException(status_code=404, detail=f"unknown run: {run_id}") from None
    except TimeoutError as exc:
        raise RuntimeError(str(exc)) from exc


def _telemetry(ctx: ToolContext, arguments: dict) -> dict:
    result = _handler("GET /api/runs/{run_id}/telemetry", path=("run_id",))(ctx, arguments)
    limit = arguments.get("max_points", 200)
    if isinstance(limit, bool) or not isinstance(limit, int) or not 2 <= limit <= 500:
        raise ValueError("max_points: must be an integer from 2 to 500")
    if len(result.get("time_s", [])) <= limit:
        return result
    count = len(result["time_s"])
    indices = [round(i * (count - 1) / (limit - 1)) for i in range(limit)]
    return {
        **result,
        "time_s": [result["time_s"][i] for i in indices],
        "channels": {
            name: {**channel, "time_s": [channel.get("time_s", result["time_s"])[i] for i in indices],
                   "values": [channel["values"][i] for i in indices]}
            for name, channel in result.get("channels", {}).items()
        },
        "downsampled": True,
        "source_point_count": count,
    }


def _cost_axis(arguments: dict) -> int:
    axes = arguments.get("axes")
    if not isinstance(axes, list) or not all(isinstance(a, dict) and isinstance(a.get("values"), list) for a in axes):
        return 0
    return math.prod(len(a["values"]) for a in axes)


def _cost_optimization(arguments: dict) -> int:
    budget = arguments.get("budget")
    return budget if isinstance(budget, int) and not isinstance(budget, bool) else 0


def _delete_vehicle(ctx: ToolContext, arguments: dict) -> dict:
    vehicle_id = arguments["vehicle_id"]
    try:
        ctx.app.state.vehicles.delete(vehicle_id)
    except KeyError:
        raise HTTPException(status_code=404, detail=f"unknown vehicle: {vehicle_id}") from None
    except BuiltinVehicleError:
        raise HTTPException(
            status_code=409,
            detail=f"vehicle {vehicle_id} is built in; it cannot be deleted",
        ) from None
    return {"deleted": vehicle_id}


def _vehicle_model_info(ctx: ToolContext, arguments: dict) -> dict:
    vehicle_id = arguments["vehicle_id"]
    try:
        data = ctx.app.state.vehicles.get_model(vehicle_id)
    except KeyError:
        raise HTTPException(
            status_code=404, detail=f"unknown vehicle or model: {vehicle_id}"
        ) from None
    return {"vehicle_id": vehicle_id, "media_type": "model/gltf-binary", "size_bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def _upload_vehicle_model(ctx: ToolContext, arguments: dict) -> dict:
    vehicle_id = arguments["vehicle_id"]
    encoded = arguments["glb_base64"]
    if not isinstance(encoded, str):
        raise ValueError("glb_base64: must be a base64 string")
    try:
        data = base64.b64decode(encoded, validate=True)
    except (ValueError, TypeError):
        raise ValueError("glb_base64: not valid base64") from None
    try:
        return ctx.app.state.vehicles.set_model(vehicle_id, data)
    except KeyError:
        raise HTTPException(status_code=404, detail=f"unknown vehicle: {vehicle_id}") from None
    except BuiltinVehicleError:
        raise HTTPException(
            status_code=409,
            detail=f"vehicle {vehicle_id} is built in; its model cannot be replaced",
        ) from None
    except VehicleValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from None


def build_tools(app: Any) -> list[Tool]:
    study = {"study_id": _string("study identifier")}
    tools = [
        Tool("list_studies", "List available studies.", _schema({}), ("GET /api/studies",), _handler("GET /api/studies")),
        Tool("get_study", "Get one study and its parameters.", _schema(study, ["study_id"]), ("GET /api/studies/{study_id}",), _handler("GET /api/studies/{study_id}", path=("study_id",))),
        Tool("list_circuits", "List circuits.", _schema({}), ("GET /api/circuits",), _handler("GET /api/circuits")),
        Tool("list_corridors", "List corridors.", _schema({}), ("GET /api/corridors",), _handler("GET /api/corridors")),
        Tool("start_run", "Start one reduced-order study run.", _schema({**study, "parameters": {"type": "object"}, "seed": {"type": "integer"}, "vehicle_id": _string("optional vehicle identifier; its parameters are the base")}, ["study_id"]), ("POST /api/runs",), _handler("POST /api/runs", body=True), lambda _a: 1),
        Tool("get_run", "Get a run record.", _schema({"run_id": _string("run identifier")}, ["run_id"]), ("GET /api/runs/{run_id}",), _handler("GET /api/runs/{run_id}", path=("run_id",))),
        Tool("wait_for_run", "Wait for a run to finish.", _schema({"run_id": _string("run identifier"), "timeout_s": {"type": "number"}}, ["run_id"]), ("GET /api/runs/{run_id}",), _wait),
        Tool("list_runs", "List run records.", _schema({}), ("GET /api/runs",), _handler("GET /api/runs")),
        Tool("get_telemetry", "Get bounded run telemetry.", _schema({"run_id": _string("run identifier"), "max_points": {"type": "integer", "minimum": 2, "maximum": 500}}, ["run_id"]), ("GET /api/runs/{run_id}/telemetry",), _telemetry),
        Tool("compare_runs", "Compare completed runs.", _schema({"run_ids": {"type": "array", "items": {"type": "string"}, "minItems": 1}}, ["run_ids"]), ("GET /api/compare",), _handler("GET /api/compare", query=True)),
        Tool("save_setup", "Save a named study setup.", _schema({"name": {"type": "string"}, **study, "parameters": {"type": "object"}}, ["name", "study_id"]), ("POST /api/setups",), _handler("POST /api/setups", body=True)),
        Tool("list_setups", "List saved setups.", _schema({}), ("GET /api/setups",), _handler("GET /api/setups")),
        Tool("get_setup", "Get a saved setup.", _schema({"setup_id": _string("setup identifier")}, ["setup_id"]), ("GET /api/setups/{setup_id}",), _handler("GET /api/setups/{setup_id}", path=("setup_id",))),
        Tool("start_sweep", "Start a parameter sweep.", _schema({**study, "base_parameters": {"type": "object"}, "axes": {"type": "array"}, "seed": {"type": "integer"}}, ["study_id", "axes"]), ("POST /api/sweeps",), _handler("POST /api/sweeps", body=True), _cost_axis),
        Tool("get_sweep", "Get a sweep record.", _schema({"sweep_id": _string("sweep identifier")}, ["sweep_id"]), ("GET /api/sweeps/{sweep_id}",), _handler("GET /api/sweeps/{sweep_id}", path=("sweep_id",))),
        Tool("list_sweeps", "List sweeps.", _schema({}), ("GET /api/sweeps",), _handler("GET /api/sweeps")),
        Tool("start_optimization", "Start a bounded optimization.", _schema({**study, "base_parameters": {"type": "object"}, "variables": {"type": "array"}, "budget": {"type": "integer"}, "seed": {"type": "integer"}}, ["study_id", "variables", "budget"]), ("POST /api/optimizations",), _handler("POST /api/optimizations", body=True), _cost_optimization),
        Tool("get_optimization", "Get an optimization record.", _schema({"optimization_id": _string("optimization identifier")}, ["optimization_id"]), ("GET /api/optimizations/{optimization_id}",), _handler("GET /api/optimizations/{optimization_id}", path=("optimization_id",))),
        Tool("list_optimizations", "List optimizations.", _schema({}), ("GET /api/optimizations",), _handler("GET /api/optimizations")),
        Tool("explain_run", "Explain a completed run through the existing assistant endpoint.", _schema({"run_id": _string("run identifier")}, ["run_id"]), ("POST /api/assistant/explain",), _handler("POST /api/assistant/explain", body=True)),
        Tool("list_vehicles", "List vehicle records.", _schema({}), ("GET /api/vehicles",), _handler("GET /api/vehicles")),
        Tool("get_vehicle", "Get one vehicle record.", _schema({"vehicle_id": _string("vehicle identifier")}, ["vehicle_id"]), ("GET /api/vehicles/{vehicle_id}",), _handler("GET /api/vehicles/{vehicle_id}", path=("vehicle_id",))),
        Tool("import_vehicle", "Import a vehicle file.", _schema({"format": _string("vehicle file format"), "format_version": {"type": "integer"}, "name": _string("vehicle name"), "description": _string("description"), "study_id": _string("study identifier"), "parameters": {"type": "object"}}, ["format", "format_version", "name", "study_id"]), ("POST /api/vehicles",), _handler("POST /api/vehicles", body=True)),
        Tool("export_vehicle", "Export a vehicle file.", _schema({"vehicle_id": _string("vehicle identifier")}, ["vehicle_id"]), ("GET /api/vehicles/{vehicle_id}/export",), _handler("GET /api/vehicles/{vehicle_id}/export", path=("vehicle_id",))),
        Tool("delete_vehicle", "Delete a user vehicle.", _schema({"vehicle_id": _string("vehicle identifier")}, ["vehicle_id"]), ("DELETE /api/vehicles/{vehicle_id}",), _delete_vehicle),
        Tool("get_vehicle_model_info", "Get vehicle model metadata without raw bytes.", _schema({"vehicle_id": _string("vehicle identifier")}, ["vehicle_id"]), ("GET /api/vehicles/{vehicle_id}/model",), _vehicle_model_info),
        Tool("upload_vehicle_model", "Upload a base64 encoded vehicle GLB model.", _schema({"vehicle_id": _string("vehicle identifier"), "glb_base64": _string("base64 GLB bytes")}, ["vehicle_id", "glb_base64"]), ("PUT /api/vehicles/{vehicle_id}/model",), _upload_vehicle_model),
    ]
    for tool in tools:
        for api in tool.api:
            _route(app, api)
    return tools


def tool_catalog(tools: list[Tool]) -> list[dict]:
    return [{"name": t.name, "description": t.description, "input_schema": t.input_schema, "api": list(t.api)} for t in tools]


def execute_tool(ctx: ToolContext, tools_by_name: dict[str, Tool], name: str, arguments: Any) -> dict:
    if not isinstance(arguments, dict):
        return {"error": "arguments: must be an object"}
    tool = tools_by_name.get(name)
    if tool is None:
        return {"error": f"unknown tool: {name}"}
    try:
        cost = tool.run_cost(arguments)
        if ctx.runs_started + cost > ctx.max_runs:
            remaining = max(0, ctx.max_runs - ctx.runs_started)
            return {"error": f"max_runs exceeded: remaining budget is {remaining}"}
        value = tool.handler(ctx, arguments)
        ctx.runs_started += cost
        return {"result": {"claim_level": CLAIM_LEVEL, "data": value}}
    except HTTPException as exc:
        return {"error": f"HTTP {exc.status_code}: {exc.detail}"}
    except Exception as exc:  # tool failures are model-visible, never HTTP 500
        return {"error": f"{type(exc).__name__}: {exc}"}
