from typing import Any

from fastapi import Request, status
from fastapi.responses import JSONResponse
import httpx
from pydantic import BaseModel


class ErrorResponse(BaseModel):
    status_code: int
    error_type: str
    message: str


async def app_error_handler(_request: Request, exception: Exception) -> JSONResponse:
    if isinstance(exception, httpx.RequestError):
        error_response: dict[str, Any] = ErrorResponse(
            status_code=status.HTTP_502_BAD_GATEWAY,
            error_type=type(exception).__name__,
            message=f"Upstream service is unavailable: {exception.request.url}",
        ).model_dump(mode="json")
        return JSONResponse(status_code=status.HTTP_502_BAD_GATEWAY, content=error_response)

    error_response = ErrorResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        error_type=type(exception).__name__,
        message="An internal error occurred",
    ).model_dump(mode="json")
    return JSONResponse(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, content=error_response)
