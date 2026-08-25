from dataclasses import field
from typing import ClassVar

from report_service.application.errors.base import ApplicationError, error
from report_service.application.errors.status_code import StatusCode


@error
class UpstreamServiceError(ApplicationError):
    code: ClassVar[str] = StatusCode.UPSTREAM_SERVICE_ERROR
    msg: str = "Upstream service '{service}' request failed: {reason}"

    service: str = field(kw_only=True)
    reason: str = field(kw_only=True)
