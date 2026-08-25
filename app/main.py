from __future__ import annotations

import logging
import time
import uuid
from collections.abc import Callable
from typing import Any, Optional

from fastapi import FastAPI, Query, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.config import Settings
from app.core.config import get_settings as load_settings


class HealthResponse(BaseModel):
    status: str


class VersionResponse(BaseModel):
    service: str
    version: str


class ErrorPayload(BaseModel):
    code: str
    message: str
    request_id: str


class ErrorEnvelope(BaseModel):
    error: ErrorPayload


class RequestIDMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: Callable[[Request], Any]) -> Any:
        incoming_id = request.headers.get("x-request-id")
        request_id = self._select_request_id(incoming_id)
        request.state.request_id = request_id
        response = await call_next(request)
        response.headers["x-request-id"] = request_id
        return response

    def _select_request_id(self, incoming_id: str | None) -> str:
        if incoming_id is None:
            return str(uuid.uuid4())
        candidate = incoming_id.strip()
        if not candidate or len(candidate) > 128 or any(char.isspace() for char in candidate):
            return str(uuid.uuid4())
        return candidate


class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: Callable[[Request], Any]) -> Any:
        started = time.perf_counter()
        response = await call_next(request)
        duration_ms = round((time.perf_counter() - started) * 1000, 2)
        logger = logging.getLogger("gateway")
        logger.info(
            "request_completed",
            extra={
                "request_id": getattr(request.state, "request_id", "-"),
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
                "duration_ms": duration_ms,
            },
        )
        return response


def create_app(settings: Settings | None = None) -> FastAPI:
    resolved_settings = settings or load_settings()

    log_level = getattr(logging, resolved_settings.log_level.upper(), logging.INFO)
    logging.basicConfig(
        level=log_level,
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )
    logger = logging.getLogger("gateway")
    logger.setLevel(log_level)

    app = FastAPI(
        title="Real-Time ML Inference Gateway",
        description="Week 1 FastAPI foundation for a real-time inference platform.",
        version=resolved_settings.service_version,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_middleware(RequestIDMiddleware)
    app.add_middleware(LoggingMiddleware)

    @app.get("/health/live", response_model=HealthResponse)
    async def health_live(limit: Optional[int] = Query(default=None, ge=1)) -> HealthResponse:
        del limit
        return HealthResponse(status="ok")

    @app.get("/health/ready", response_model=HealthResponse)
    async def health_ready() -> HealthResponse:
        return HealthResponse(status="ready")

    @app.get("/version", response_model=VersionResponse)
    async def version() -> VersionResponse:
        return VersionResponse(
            service=resolved_settings.service_name,
            version=resolved_settings.service_version,
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request,
        exc: RequestValidationError,
    ) -> JSONResponse:
        del exc
        request_id = getattr(request.state, "request_id", "-")
        body = ErrorEnvelope(
            error=ErrorPayload(
                code="validation_error",
                message="Request validation failed",
                request_id=request_id,
            )
        )
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content=body.model_dump(),
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(
        request: Request,
        exc: Exception,
    ) -> JSONResponse:
        request_id = getattr(request.state, "request_id", "-")
        logger.exception(
            "Unhandled exception",
            extra={"request_id": request_id, "exception": str(exc)},
        )
        body = ErrorEnvelope(
            error=ErrorPayload(
                code="internal_server_error",
                message="Internal server error",
                request_id=request_id,
            )
        )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=body.model_dump(),
        )

    return app


app = create_app()


def get_settings() -> Settings:
    return load_settings()
