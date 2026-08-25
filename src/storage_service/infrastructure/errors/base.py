from typing import ClassVar

from storage_service.domain.errors.base import AppError, error
from storage_service.infrastructure.errors.status_code import StatusCode


@error
class InfrastructureError(AppError):
    code: ClassVar[str] = StatusCode.INFRASTRUCTURE_ERROR
    msg: str = "An infrastructure error occurred"
