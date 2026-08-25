from dataclasses import field
from typing import ClassVar

from report_service.application.errors.base import error
from report_service.infrastructure.errors.base import InfrastructureError
from report_service.infrastructure.errors.status_code import StatusCode


@error
class MissingTraceIdError(InfrastructureError):
    code: ClassVar[str] = StatusCode.MISSING_TRACE_ID_ERROR
    msg: str = "Required trace id header '{header}' is missing"

    header: str = field(kw_only=True)
