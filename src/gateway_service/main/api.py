from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from typing import TYPE_CHECKING, Any

from dishka.integrations.fastapi import setup_dishka
from fastapi import FastAPI
import httpx
from starlette.middleware.cors import CORSMiddleware
import uvicorn

from gateway_service.application.errors import AuthenticationError
from gateway_service.infrastructure.tracing.errors import MissingTraceIdError
from gateway_service.main.config.config import Config, load_config
from gateway_service.main.di.container import create_container
from gateway_service.main.logs import configure_logging
from gateway_service.presentation.api.handlers.error import app_error_handler
from gateway_service.presentation.api.middlewares.tracing import TracingMiddleware
from gateway_service.presentation.api.routes import router as api_router


if TYPE_CHECKING:
    from dishka import AsyncContainer


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
    yield
    await app.state.dishka_container.close()


def create_app(config: Config) -> FastAPI:
    configure_logging(config.logging)

    app = FastAPI(
        title="Gateway Service API",
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan,
    )

    container: AsyncContainer = create_container(config)

    # Middlewares run in reverse registration order, so CORS ends up outermost and
    # tracing innermost — the latter needs the dishka container to already be set up.
    _include_tracing(app, config)
    setup_dishka(container, app)
    _include_middlewares(app, config)
    _include_routers(app)
    _include_handlers(app)

    return app


def _include_tracing(app: FastAPI, config: Config) -> None:
    app.add_middleware(TracingMiddleware, trace_id_header=config.tracing.trace_id_header)


def _include_middlewares(app: FastAPI, config: Config) -> None:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=config.api.cors.allow_origins,
        allow_credentials=config.api.cors.allow_credentials,
        allow_methods=config.api.cors.allow_methods,
        allow_headers=config.api.cors.allow_headers,
        max_age=config.api.cors.max_age,
    )


def _include_routers(app: FastAPI) -> None:
    app.include_router(api_router)


def _include_handlers(app: FastAPI) -> None:
    app.add_exception_handler(MissingTraceIdError, app_error_handler)
    app.add_exception_handler(AuthenticationError, app_error_handler)
    app.add_exception_handler(httpx.HTTPError, app_error_handler)
    app.add_exception_handler(Exception, app_error_handler)


def app_factory() -> FastAPI:
    return create_app(load_config())


def main() -> None:
    config: Config = load_config()
    log_config: dict[str, Any] = configure_logging(config.logging)

    uvicorn.run(
        "gateway_service.main.api:app_factory",
        factory=True,
        host=config.api.host,
        port=config.api.port,
        reload=config.api.debug,
        workers=config.api.workers,
        log_config=log_config,
        access_log=False,
    )


if __name__ == "__main__":
    main()
