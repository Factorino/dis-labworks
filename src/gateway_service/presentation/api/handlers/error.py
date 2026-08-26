from collections.abc import Mapping
from types import MappingProxyType
from typing import Any, Final

from fastapi import Request, status
from fastapi.responses import JSONResponse
import httpx
from pydantic import BaseModel
import structlog

from gateway_service.application.errors import AuthenticationError
from gateway_service.infrastructure.tracing.errors import MissingTraceIdError


# RFC 9110 requires a challenge on every 401; the scheme is the only one we issue.
_UNAUTHORIZED_HEADERS: Final[Mapping[str, str]] = MappingProxyType({"WWW-Authenticate": "Bearer"})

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

    return JSONResponse(
        status_code=error_status_code,
        content=error_response,
        headers=_unauthorized_headers(error_status_code),
    )


def _unauthorized_headers(error_status_code: int) -> dict[str, str] | None:
    if error_status_code != status.HTTP_401_UNAUTHORIZED:
        return None
    return dict(_UNAUTHORIZED_HEADERS)


def _get_error_status_code(exception: Exception) -> int:
    if isinstance(exception, MissingTraceIdError):
        return status.HTTP_400_BAD_REQUEST
    if isinstance(exception, AuthenticationError):
        return status.HTTP_401_UNAUTHORIZED
    if isinstance(exception, httpx.RequestError):
        return status.HTTP_502_BAD_GATEWAY
    return status.HTTP_500_INTERNAL_SERVER_ERROR


def _get_error_message(exception: Exception, error_status_code: int) -> str:
    if isinstance(exception, MissingTraceIdError | AuthenticationError):
        return str(exception)
    if isinstance(exception, httpx.RequestError):
        return f"Upstream service is unavailable: {exception.request.url}"
    if error_status_code >= status.HTTP_500_INTERNAL_SERVER_ERROR:
        return "An internal error occurred"
    return str(exception)
