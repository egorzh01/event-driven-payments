from __future__ import annotations

from contextlib import asynccontextmanager
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Literal

from dishka import STRICT_VALIDATION, make_async_container
from dishka.integrations.fastapi import FastapiProvider, setup_dishka
from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.middleware.gzip import GZipMiddleware

from event_driven_payments.application.errors import AppError
from event_driven_payments.cmd.configs import ApiConfig, PostgresConfig
from event_driven_payments.cmd.dishka_providers import (
    PresentersProvider,
    RepositoriesProvider,
    SQLAlchemyProvider,
    UseCasesProvider,
)
from event_driven_payments.presentation.api.routers import (
    router as api_router,
)

if TYPE_CHECKING:
    from collections.abc import AsyncGenerator

    from starlette.middleware.base import RequestResponseEndpoint


def create_app(
    mode: Literal["DEV", "TEST", "PROD"],
) -> FastAPI:
    @asynccontextmanager
    async def lifespan(
        _app: FastAPI,
    ) -> AsyncGenerator[None]:
        yield
        await _app.state.dishka_container.close()

    app = FastAPI(
        lifespan=lifespan,
        title="Event Driven Payments API",
        root_path="/api",
    )

    # __________________________ Exceptions __________________________ #

    @app.exception_handler(AppError)
    async def app_error_handler(
        request: Request,  # noqa: ARG001
        exc: AppError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=exc.http_status_code,
            content={
                "detail": {
                    "code": exc.code,
                },
            },
        )

    # __________________________ Middlewares __________________________ #

    if mode != "PROD":
        app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )

    app.add_middleware(
        GZipMiddleware,
        minimum_size=1000,
    )

    @app.middleware("http")
    async def add_process_time_header(
        request: Request,
        call_next: RequestResponseEndpoint,
    ) -> Response:
        start_time = datetime.now(UTC)
        response = await call_next(request)
        response.headers["X-Process-Time"] = str(
            {(datetime.now(UTC) - start_time).total_seconds()},
        )
        return response

    @app.middleware("http")
    async def auth(
        request: Request,
        call_next: RequestResponseEndpoint,
    ) -> Response:
        if not request.headers.get("X-API-Key"):
            return JSONResponse(
                status_code=401,
                content={
                    "detail": {"code": "UNAUTHORIZED"},
                },
            )
        return await call_next(request)

    # __________________________ Routers __________________________ #
    app.include_router(
        router=api_router,
    )
    return app


def create_production_app() -> FastAPI:
    cfg = ApiConfig()
    app = create_app(mode=cfg.base.mode)
    ioc = make_async_container(
        RepositoriesProvider(),
        SQLAlchemyProvider(),
        PresentersProvider(),
        UseCasesProvider(),
        FastapiProvider(),
        context={
            PostgresConfig: cfg.postgres,
        },
        validation_settings=STRICT_VALIDATION,
    )
    setup_dishka(ioc, app)
    return app


app = create_production_app()
