from dataclasses import field
from typing import Any, ClassVar

from patient_service.application.errors.status_code import StatusCode
from patient_service.domain.errors.base import AppError, error


@error
class ApplicationError(AppError):
    code: ClassVar[str] = StatusCode.APPLICATION_ERROR
    msg: str = "An application error occurred"


@error
class InternalError(ApplicationError):
    code: ClassVar[str] = StatusCode.INTERNAL_ERROR
    msg: str = "An internal error occurred"


@error
class UnexpectedError(ApplicationError):
    code: ClassVar[str] = StatusCode.UNEXPECTED_ERROR
    msg: str = "An unexpected error occurred"


@error
class NotFoundError(ApplicationError):
    code: ClassVar[str] = StatusCode.NOT_FOUND_ERROR
    msg: str = "{entity} with id={uid} not found"

    entity: str = field(kw_only=True)
    uid: Any = field(kw_only=True)


@error
class AlreadyExistsError(ApplicationError):
    code: ClassVar[str] = StatusCode.ALREADY_EXISTS_ERROR
    msg: str = "{entity} already exists"

    entity: str = field(kw_only=True)
