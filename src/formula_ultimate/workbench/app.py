"""FastAPI application factory for the workbench."""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles

from formula_ultimate.workbench import CLAIM_LEVEL, WORKBENCH_VERSION
from formula_ultimate.workbench.studies import get_study, list_studies


def create_app(data_dir: str | Path, static_dir: str | Path | None = None) -> FastAPI:
    """Build the workbench app. All state lives under ``data_dir``."""
    data_path = Path(data_dir)
    data_path.mkdir(parents=True, exist_ok=True)

    app = FastAPI(title="Formula Ultimate Workbench", version=WORKBENCH_VERSION)
    app.state.data_dir = data_path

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

    # Mounted last so the API routes take precedence over the static UI.
    if static_dir is not None:
        static_path = Path(static_dir)
        if not static_path.is_dir():
            raise FileNotFoundError(f"static_dir does not exist: {static_path}")
        app.mount("/", StaticFiles(directory=static_path, html=True), name="ui")

    return app
