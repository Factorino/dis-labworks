from collections.abc import Mapping
from types import MappingProxyType
from typing import Any, Final

from fastapi import Request, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from report_service.application.errors.base import AppError, InternalError, UnexpectedError


_ERROR_STATUS_CODE: Final[Mapping[type[AppError], int]] = MappingProxyType(
    {
        InternalError: status.HTTP_500_INTERNAL_SERVER_ERROR,
        UnexpectedError: status.HTTP_500_INTERNAL_SERVER_ERROR,
        # Fallback
        AppError: status.HTTP_500_INTERNAL_SERVER_ERROR,
    }
)


class ErrorResponse(BaseModel):
    status_code: int
    error_type: str
    message: str
    detail: dict[str, Any] = {}


def _get_error_status_code(exception: AppError) -> int:
    for cls in type(exception).mro():
        if cls in _ERROR_STATUS_CODE:
            return _ERROR_STATUS_CODE[cls]
    return status.HTTP_500_INTERNAL_SERVER_ERROR


def _get_error_type(exception: AppError) -> str:
    return type(exception).__qualname__


def _get_error_message(exception: AppError) -> str:
    return str(exception) if exception.args else f"{type(exception).__name__}: no message provided"


def _get_error_detail(exception: AppError) -> dict[str, Any]:
    return exception.context


async def app_error_handler(_request: Request, exception: Exception) -> JSONResponse:
    error: AppError = exception if isinstance(exception, AppError) else UnexpectedError()
    error_status_code: int = _get_error_status_code(error)

    error_response: dict[str, Any] = ErrorResponse(
        status_code=error_status_code,
        error_type=_get_error_type(error),
        message=_get_error_message(error),
        detail=_get_error_detail(error),
    ).model_dump(mode="json")

    return JSONResponse(status_code=error_status_code, content=error_response)
