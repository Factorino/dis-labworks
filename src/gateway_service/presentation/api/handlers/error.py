from typing import Any

from fastapi import Request, status
from fastapi.responses import JSONResponse
import httpx
from pydantic import BaseModel
import structlog

from gateway_service.infrastructure.tracing.errors import MissingTraceIdError


_logger: structlog.stdlib.BoundLogger = structlog.stdlib.get_logger(__name__)


class ErrorResponse(BaseModel):
    status_code: int
    error_type: str
    message: str


async def app_error_handler(_request: Request, exception: Exception) -> JSONResponse:
    error_status_code: int = _get_error_status_code(exception)
    error_response: dict[str, Any] = ErrorResponse(
        status_code=error_status_code,
        error_type=type(exception).__name__,
        message=_get_error_message(exception, error_status_code),
    ).model_dump(mode="json")

    if error_status_code >= status.HTTP_500_INTERNAL_SERVER_ERROR:
        await _logger.aerror("request.failed", exc_info=exception, **error_response)
    else:
        await _logger.awarning("request.failed", **error_response)

    return JSONResponse(status_code=error_status_code, content=error_response)


def _get_error_status_code(exception: Exception) -> int:
    if isinstance(exception, MissingTraceIdError):
        return status.HTTP_400_BAD_REQUEST
    if isinstance(exception, httpx.RequestError):
        return status.HTTP_502_BAD_GATEWAY
    return status.HTTP_500_INTERNAL_SERVER_ERROR


def _get_error_message(exception: Exception, error_status_code: int) -> str:
    if isinstance(exception, MissingTraceIdError):
        return str(exception)
    if isinstance(exception, httpx.RequestError):
        return f"Upstream service is unavailable: {exception.request.url}"
    if error_status_code >= status.HTTP_500_INTERNAL_SERVER_ERROR:
        return "An internal error occurred"
    return str(exception)
