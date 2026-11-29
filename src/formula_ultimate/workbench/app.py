"""FastAPI application factory for the workbench."""

from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from fastapi import Body, FastAPI, HTTPException, Request, Response
from fastapi.staticfiles import StaticFiles

from formula_ultimate.workbench import CLAIM_LEVEL, WORKBENCH_VERSION
from formula_ultimate.workbench.catalogues import list_circuits, list_corridors
from formula_ultimate.workbench.runs import RunManager
from formula_ultimate.workbench.setups import SetupStore, SetupValidationError
from formula_ultimate.workbench.sweeps import SweepManager, SweepValidationError
from formula_ultimate.workbench.optimizer import OptimizationManager, OptimizationValidationError
from formula_ultimate.workbench.compare import CompareError, compare_runs
from formula_ultimate.workbench.assistant import (
    AssistantProviderError,
    AssistantUnavailableError,
    RunNotFinishedError,
    explain_run,
)
from formula_ultimate.workbench.providers import list_providers
from formula_ultimate.workbench.providers import UnknownProviderError
from formula_ultimate.workbench.chat import ChatValidationError, run_chat
from formula_ultimate.workbench.settings import (
    AssistantSettings,
    ProviderNotFoundError,
    SettingsValidationError,
    delete_provider,
    save_provider,
)
from formula_ultimate.workbench.tools import build_tools, tool_catalog
from formula_ultimate.workbench.studies import (
    ParameterValidationError,
    get_study,
    list_studies,
)
from formula_ultimate.workbench.vehicles import (
    BuiltinVehicleError, GLB_MEDIA_TYPE, VehicleStore, VehicleValidationError,
)


def _validate_seed(value: Any) -> int:
    if value is None:
        return 0
    if isinstance(value, bool) or not isinstance(value, int):
        raise HTTPException(status_code=422, detail="seed: must be an integer")
    return value


def create_app(
    data_dir: str | Path,
    static_dir: str | Path | None = None,
    assistant_client_factory=None,
    assistant_client_factories=None,
    assistant_http_client=None,
    env_file: str | Path | None = None,
) -> FastAPI:
    """Build the workbench app. All state lives under ``data_dir``.

    Assistant keys and custom providers typed in the app are saved to
    ``env_file`` (default ``<data_dir>/.env``) and read back on the next start.
    """
    data_path = Path(data_dir)
    data_path.mkdir(parents=True, exist_ok=True)
    settings = AssistantSettings(Path(env_file) if env_file is not None else data_path / ".env")

    runs = RunManager(data_path)
    setups = SetupStore(data_path)
    sweeps = SweepManager(data_path, runs)
    optimizations = OptimizationManager(data_path, runs)
    vehicles = VehicleStore(data_path)

    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        yield
        optimizations.shutdown()
        runs.shutdown()

    app = FastAPI(title="Formula Ultimate Workbench", version=WORKBENCH_VERSION, lifespan=lifespan)
    app.state.data_dir = data_path
    app.state.runs = runs
    app.state.setups = setups
    app.state.sweeps = sweeps
    app.state.optimizations = optimizations
    app.state.vehicles = vehicles
    app.state.assistant_client_factory = assistant_client_factory
    app.state.assistant_client_factories = assistant_client_factories
    app.state.assistant_http_client = assistant_http_client
    app.state.assistant_settings = settings

    @app.get("/api/health")
    def health() -> dict:
        return {
            "status": "ok",
            "service": "formula-ultimate-workbench",
            "version": WORKBENCH_VERSION,
            "claim_level": CLAIM_LEVEL,
        }

    @app.get("/api/studies")
    def studies() -> list[dict]:
        return [spec.to_dict() for spec in list_studies()]

    @app.get("/api/studies/{study_id}")
    def study(study_id: str) -> dict:
        try:
            return get_study(study_id).to_dict()
        except KeyError:
            raise HTTPException(status_code=404, detail=f"unknown study: {study_id}") from None

    @app.get("/api/circuits")
    def circuits() -> list[dict]:
        return list_circuits()

    @app.get("/api/corridors")
    def corridors() -> list[dict]:
        return list_corridors()

    @app.post("/api/runs", status_code=202)
    def create_run(body: dict = Body(...)) -> dict:
        study_id = body.get("study_id")
        if not isinstance(study_id, str):
            raise HTTPException(status_code=422, detail="study_id: must be a string")
        seed = _validate_seed(body.get("seed", 0))
        try:
            get_study(study_id)
            vehicle_id = body.get("vehicle_id")
            vehicle = None
            parameters = body.get("parameters")
            if vehicle_id is not None:
                if not isinstance(vehicle_id, str):
                    raise HTTPException(status_code=422, detail="vehicle_id: must be a string")
                try:
                    vehicle = vehicles.get(vehicle_id)
                except KeyError:
                    raise HTTPException(status_code=404, detail=f"unknown vehicle: {vehicle_id}") from None
                if vehicle["study_id"] != study_id:
                    detail = (
                        f"vehicle_id: vehicle {vehicle_id} is for study "
                        f"{vehicle['study_id']}, not {study_id}"
                    )
                    raise HTTPException(status_code=422, detail=detail)
                if parameters is None:
                    parameters = {}
                if isinstance(parameters, dict):
                    parameters = {**vehicle["parameters"], **parameters}
                return runs.submit(study_id, parameters, seed, vehicle=vehicle)
            return runs.submit(study_id, parameters, seed)
        except KeyError:
            raise HTTPException(status_code=404, detail=f"unknown study: {study_id}") from None
        except ParameterValidationError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from None

    @app.get("/api/vehicles")
    def list_vehicles() -> list[dict]:
        return vehicles.list()

    @app.get("/api/vehicles/{vehicle_id}")
    def get_vehicle(vehicle_id: str) -> dict:
        try:
            return vehicles.get(vehicle_id)
        except KeyError:
            raise HTTPException(status_code=404, detail=f"unknown vehicle: {vehicle_id}") from None

    @app.post("/api/vehicles", status_code=201)
    def create_vehicle(body: dict = Body(...)) -> dict:
        try:
            return vehicles.create(body)
        except (VehicleValidationError, ParameterValidationError) as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from None

    @app.get("/api/vehicles/{vehicle_id}/export")
    def export_vehicle(vehicle_id: str) -> dict:
        try:
            return vehicles.export(vehicle_id)
        except KeyError:
            raise HTTPException(status_code=404, detail=f"unknown vehicle: {vehicle_id}") from None

    @app.put("/api/vehicles/{vehicle_id}/model")
    async def upload_vehicle_model_route(vehicle_id: str, request: Request) -> dict:
        try:
            return vehicles.set_model(vehicle_id, await request.body())
        except KeyError:
            raise HTTPException(status_code=404, detail=f"unknown vehicle: {vehicle_id}") from None
        except BuiltinVehicleError:
            raise HTTPException(
                status_code=409,
                detail=f"vehicle {vehicle_id} is built in; its model cannot be replaced",
            ) from None
        except VehicleValidationError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from None

    @app.get("/api/vehicles/{vehicle_id}/model")
    def get_vehicle_model(vehicle_id: str) -> Response:
        try:
            data = vehicles.get_model(vehicle_id)
            return Response(content=data, media_type=GLB_MEDIA_TYPE)
        except KeyError:
            raise HTTPException(
                status_code=404, detail=f"unknown vehicle or model: {vehicle_id}"
            ) from None

    @app.delete("/api/vehicles/{vehicle_id}", status_code=204)
    def delete_vehicle(vehicle_id: str) -> Response:
        try:
            vehicles.delete(vehicle_id)
        except KeyError:
            raise HTTPException(status_code=404, detail=f"unknown vehicle: {vehicle_id}") from None
        except BuiltinVehicleError:
            raise HTTPException(
                status_code=409,
                detail=f"vehicle {vehicle_id} is built in; it cannot be deleted",
            ) from None
        return Response(status_code=204)

    @app.get("/api/runs")
    def list_runs() -> list[dict]:
        return runs.list()

    @app.get("/api/runs/{run_id}")
    def get_run(run_id: str) -> dict:
        try:
            return runs.get(run_id)
        except KeyError:
            raise HTTPException(status_code=404, detail=f"unknown run: {run_id}") from None

    @app.get("/api/runs/{run_id}/telemetry")
    def get_telemetry(run_id: str) -> dict:
        try:
            return runs.telemetry(run_id)
        except KeyError:
            raise HTTPException(status_code=404, detail=f"unknown run: {run_id}") from None

    @app.post("/api/setups", status_code=201)
    def create_setup(body: dict = Body(...)) -> dict:
        study_id = body.get("study_id")
        if not isinstance(study_id, str):
            raise HTTPException(status_code=422, detail="study_id: must be a string")
        try:
            return setups.create(body.get("name"), study_id, body.get("parameters"))
        except KeyError:
            raise HTTPException(status_code=404, detail=f"unknown study: {study_id}") from None
        except (ParameterValidationError, SetupValidationError) as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from None

    @app.get("/api/setups")
    def list_setups() -> list[dict]:
        return setups.list()

    @app.get("/api/setups/{setup_id}")
    def get_setup(setup_id: str) -> dict:
        try:
            return setups.get(setup_id)
        except KeyError:
            raise HTTPException(status_code=404, detail=f"unknown setup: {setup_id}") from None

    @app.post("/api/sweeps", status_code=202)
    def create_sweep(body: dict = Body(...)) -> dict:
        study_id = body.get("study_id")
        if not isinstance(study_id, str):
            raise HTTPException(status_code=422, detail="study_id: must be a string")
        try:
            return sweeps.create(
                study_id,
                body.get("base_parameters"),
                body.get("axes"),
                0 if body.get("seed", 0) is None else body.get("seed", 0),
            )
        except KeyError:
            raise HTTPException(status_code=404, detail=f"unknown study: {study_id}") from None
        except (ParameterValidationError, SweepValidationError) as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from None

    @app.get("/api/sweeps")
    def list_sweeps() -> list[dict]:
        return sweeps.list()

    @app.get("/api/sweeps/{sweep_id}")
    def get_sweep(sweep_id: str) -> dict:
        try:
            return sweeps.get(sweep_id)
        except KeyError:
            raise HTTPException(status_code=404, detail=f"unknown sweep: {sweep_id}") from None

    @app.post("/api/optimizations", status_code=202)
    def create_optimization(body: dict = Body(...)) -> dict:
        study_id = body.get("study_id")
        if not isinstance(study_id, str):
            raise HTTPException(status_code=422, detail="study_id: must be a string")
        seed = 0 if body.get("seed") is None else body.get("seed")
        try:
            return optimizations.create(
                study_id,
                body.get("base_parameters"),
                body.get("variables"),
                body.get("budget"),
                seed,
            )
        except KeyError:
            raise HTTPException(status_code=404, detail=f"unknown study: {study_id}") from None
        except (ParameterValidationError, OptimizationValidationError) as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from None

    @app.get("/api/optimizations")
    def list_optimizations() -> list[dict]:
        return optimizations.list()

    @app.get("/api/optimizations/{optimization_id}")
    def get_optimization(optimization_id: str) -> dict:
        try:
            return optimizations.get(optimization_id)
        except KeyError:
            raise HTTPException(status_code=404, detail=f"unknown optimization: {optimization_id}") from None

    @app.get("/api/compare")
    def compare(run_ids: str | None = None) -> dict:
        ids = [] if run_ids is None else [item.strip() for item in run_ids.split(",") if item.strip()]
        if not ids:
            raise HTTPException(status_code=422, detail="run_ids: must not be empty")
        records = []
        for run_id in ids:
            try:
                records.append(runs.get(run_id))
            except KeyError:
                raise HTTPException(status_code=404, detail=f"unknown run: {run_id}") from None
        try:
            return compare_runs(records)
        except CompareError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from None

    @app.post("/api/assistant/explain")
    def assistant_explain(body: dict = Body(...)) -> dict:
        run_id = body.get("run_id")
        if not isinstance(run_id, str):
            raise HTTPException(status_code=422, detail="run_id: must be a string")
        try:
            record = runs.get(run_id)
        except KeyError:
            raise HTTPException(status_code=404, detail=f"unknown run: {run_id}") from None
        try:
            return explain_run(record, environ=settings.environ(), client_factory=app.state.assistant_client_factory)
        except RunNotFinishedError as exc:
            raise HTTPException(status_code=409, detail=str(exc)) from None
        except AssistantUnavailableError as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from None
        except AssistantProviderError as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from None

    def _provider_rows() -> list[dict]:
        return list_providers(settings.environ(), saved=settings.saved())

    @app.get("/api/assistant/providers")
    def assistant_providers() -> list[dict]:
        return _provider_rows()

    @app.put("/api/assistant/providers/{name}")
    async def save_assistant_provider(name: str, request: Request) -> list[dict]:
        # JSON only: a cross-site form cannot send this without a CORS preflight.
        if not request.headers.get("content-type", "").lower().startswith("application/json"):
            raise HTTPException(status_code=415, detail="send the settings as application/json")
        try:
            body = await request.json()
        except ValueError:
            raise HTTPException(status_code=422, detail="body: must be valid JSON") from None
        try:
            save_provider(settings, name, body)
        except SettingsValidationError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from None
        except OSError as exc:
            raise HTTPException(status_code=500, detail=f"could not write {settings.path.name}: {type(exc).__name__}") from None
        return _provider_rows()

    @app.delete("/api/assistant/providers/{name}")
    def delete_assistant_provider(name: str) -> list[dict]:
        try:
            delete_provider(settings, name)
        except ProviderNotFoundError as exc:
            raise HTTPException(status_code=404, detail=exc.args[0]) from None
        except OSError as exc:
            raise HTTPException(status_code=500, detail=f"could not write {settings.path.name}: {type(exc).__name__}") from None
        return _provider_rows()

    @app.get("/api/assistant/tools")
    def assistant_tools() -> list[dict]:
        return tool_catalog(app.state.assistant_tools)

    @app.post("/api/assistant/chat")
    def assistant_chat(body: dict = Body(...)) -> dict:
        try:
            return run_chat(
                app, body.get("messages"), provider=body.get("provider"), model=body.get("model"),
                max_tool_calls=12 if body.get("max_tool_calls") is None else body.get("max_tool_calls"),
                max_runs=50 if body.get("max_runs") is None else body.get("max_runs"),
                environ=settings.environ(),
                client_factories=app.state.assistant_client_factories,
                http_client=app.state.assistant_http_client,
            )
        except (ChatValidationError, UnknownProviderError) as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from None
        except AssistantUnavailableError as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from None
        except AssistantProviderError as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from None

    app.state.assistant_tools = build_tools(app)

    # Mounted last so the API routes take precedence over the static UI.
    if static_dir is not None:
        static_path = Path(static_dir)
        if not static_path.is_dir():
            raise FileNotFoundError(f"static_dir does not exist: {static_path}")
        app.mount("/", StaticFiles(directory=static_path, html=True), name="ui")

    return app
