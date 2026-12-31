"""FastAPI application for the AXIOMIES MVP backend."""
from __future__ import annotations

import json
import logging
import time
import uuid

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from . import (
    account_routes,
    auth_routes,
    chat_routes,
    document_routes,
    jobs,
    note_routes,
    study_routes,
)
from .config import Settings, default_settings
from .db import init_db, make_engine, make_session_factory
from .deps import ApiError
from .gateway import Gateway
from .security import MemoryEmailSender
from .storage import LocalObjectStore

log = logging.getLogger("axiomies.request")


def create_app(
    settings: Settings | None = None,
    engine=None,
    gateway: Gateway | None = None,
    email_sender=None,
) -> FastAPI:
    settings = settings or default_settings()
    engine = engine or make_engine(settings.database_url)
    init_db(engine)
    app = FastAPI(title="AXIOMIES API", version="v1", docs_url=None, redoc_url=None)
    app.state.settings = settings
    app.state.engine = engine
    app.state.session_factory = make_session_factory(engine)
    app.state.gateway = gateway or Gateway({})
    app.state.email_sender = email_sender or MemoryEmailSender()
    app.state.store = LocalObjectStore(settings.storage_dir)

    @app.middleware("http")
    async def correlation_and_log(request: Request, call_next):
        request_id = request.headers.get("X-Request-Id") or uuid.uuid4().hex[:12]
        request.state.request_id = request_id
        start = time.monotonic()
        response = await call_next(request)
        response.headers["X-Request-Id"] = request_id
        # Content-free structured log (OPS-01): method, path, status, timing only.
        log.info(
            json.dumps(
                {
                    "request_id": request_id,
                    "method": request.method,
                    "path": request.url.path,
                    "status": response.status_code,
                    "duration_ms": round((time.monotonic() - start) * 1000, 2),
                }
            )
        )
        return response

    @app.exception_handler(ApiError)
    async def api_error_handler(request: Request, exc: ApiError):
        payload = {
            "code": exc.code,
            "message": exc.message,
            "request_id": getattr(request.state, "request_id", ""),
        }
        if exc.details:
            payload["details"] = exc.details
        return JSONResponse(status_code=exc.status, content=payload, headers=exc.headers)

    @app.exception_handler(RequestValidationError)
    async def validation_handler(request: Request, exc: RequestValidationError):
        fields = [{"loc": list(e.get("loc", [])), "type": e.get("type", "invalid")} for e in exc.errors()]
        return JSONResponse(
            status_code=422,
            content={
                "code": "validation_error",
                "message": "The request is invalid.",
                "request_id": getattr(request.state, "request_id", ""),
                "details": {"fields": fields},
            },
        )

    @app.exception_handler(Exception)
    async def unhandled_handler(request: Request, exc: Exception):
        log.error(
            json.dumps(
                {
                    "request_id": getattr(request.state, "request_id", ""),
                    "error": type(exc).__name__,
                }
            )
        )
        return JSONResponse(
            status_code=500,
            content={
                "code": "internal_error",
                "message": "Something went wrong.",
                "request_id": getattr(request.state, "request_id", ""),
            },
        )

    @app.get("/healthz")
    def healthz():
        return {"status": "ok"}

    @app.get("/readyz")
    def readyz(request: Request):
        from sqlalchemy import text

        with request.app.state.engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return {"status": "ready"}

    app.include_router(auth_routes.router)
    app.include_router(account_routes.router)
    app.include_router(document_routes.router)
    app.include_router(note_routes.router)
    app.include_router(study_routes.router)
    app.include_router(chat_routes.router)
    app.include_router(jobs.router)
    return app
