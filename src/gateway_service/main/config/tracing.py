from pydantic import Field

from gateway_service.main.config.base import BaseConfig


class TracingConfig(BaseConfig):
    trace_id_header: str = Field(default="X-Trace-Id", validation_alias="TRACE_ID_HEADER")
    trace_id_required: bool = Field(
        default=False,
        validation_alias="GATEWAY_TRACE_ID_REQUIRED",
    )
