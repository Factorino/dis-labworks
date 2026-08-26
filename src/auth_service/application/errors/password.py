from dataclasses import field
from typing import ClassVar

from auth_service.application.errors.base import ApplicationError
from auth_service.application.errors.status_code import StatusCode
from auth_service.domain.errors.base import error


@error
class PasswordTooLongError(ApplicationError):
    code: ClassVar[str] = StatusCode.PASSWORD_TOO_LONG_ERROR
    msg: str = "Password must not exceed {max_bytes} bytes"

    max_bytes: int = field(kw_only=True)
