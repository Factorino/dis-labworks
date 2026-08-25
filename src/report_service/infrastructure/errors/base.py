from typing import ClassVar

from report_service.application.errors.base import AppError, error
from report_service.infrastructure.errors.status_code import StatusCode


@error
class InfrastructureError(AppError):
    code: ClassVar[str] = StatusCode.INFRASTRUCTURE_ERROR
    msg: str = "An infrastructure error occurred"
