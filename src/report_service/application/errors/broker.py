from dataclasses import field
from typing import ClassVar

from report_service.application.errors.base import ApplicationError, error
from report_service.application.errors.status_code import StatusCode


@error
class ReportPublishError(ApplicationError):
    code: ClassVar[str] = StatusCode.REPORT_PUBLISH_ERROR
    msg: str = "Failed to publish report '{file_name}': {reason}"

    file_name: str = field(kw_only=True)
    reason: str = field(kw_only=True)
