from collections.abc import Awaitable, Callable
from time import perf_counter
from typing import TYPE_CHECKING, ClassVar, override

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp
import structlog

from gateway_service.infrastructure.tracing.errors import MissingTraceIdError
from gateway_service.infrastructure.tracing.trace_provider import TraceId
from gateway_service.presentation.api.handlers.error import app_error_handler


if TYPE_CHECKING:
    from dishka import AsyncContainer
    from fastapi import Request, Response


_logger: structlog.stdlib.BoundLogger = structlog.stdlib.get_logger(__name__)


class TracingMiddleware(BaseHTTPMiddleware):
    _TRACED_METHODS: ClassVar[frozenset[str]] = frozenset(
        {"GET", "POST", "PUT", "PATCH", "DELETE"}
    )
    _MS_IN_SECOND: ClassVar[int] = 1000

    def __init__(self, app: ASGIApp, trace_id_header: str) -> None:
        super().__init__(app)
        self._header: str = trace_id_header

    @override
    async def dispatch(
        self,
        request: "Request",
        call_next: Callable[["Request"], Awaitable["Response"]],
    ) -> "Response":
        if request.method not in self._TRACED_METHODS:
            return await call_next(request)

        container: AsyncContainer = request.state.dishka_container
        try:
            trace_id: TraceId = await container.get(TraceId)
        except MissingTraceIdError as error:
            return await app_error_handler(request, error)

        with structlog.contextvars.bound_contextvars(trace_id=trace_id):
            return await self._call_traced(request, call_next, trace_id)

    async def _call_traced(
        self,
        request: "Request",
        call_next: Callable[["Request"], Awaitable["Response"]],
        trace_id: TraceId,
    ) -> "Response":
        await _logger.ainfo(
            "request.started",
            method=request.method,
            path=request.url.path,
        )
        started_at: float = perf_counter()

        response: Response = await call_next(request)

        await _logger.ainfo(
            "request.finished",
            method=request.method,
            path=request.url.path,
            status_code=response.status_code,
            duration_ms=round((perf_counter() - started_at) * self._MS_IN_SECOND, 2),
        )
        response.headers[self._header] = trace_id
        return response
