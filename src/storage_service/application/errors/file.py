from dataclasses import field
from typing import ClassVar

from storage_service.application.errors.base import ApplicationError
from storage_service.application.errors.status_code import StatusCode
from storage_service.domain.errors.base import error


@error
class FileTooLargeError(ApplicationError):
    code: ClassVar[str] = StatusCode.FILE_TOO_LARGE_ERROR
    msg: str = "File is too large: {size} bytes, maximum allowed is {max_size} bytes"

    size: int = field(kw_only=True)
    max_size: int = field(kw_only=True)


@error
class StorageError(ApplicationError):
    code: ClassVar[str] = StatusCode.STORAGE_ERROR
    msg: str = "File storage operation '{operation}' failed: {reason}"

    operation: str = field(kw_only=True)
    reason: str = field(kw_only=True)
