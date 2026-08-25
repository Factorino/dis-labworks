from pydantic import Field

from report_service.main.config.base import BaseConfig


class LoggingConfig(BaseConfig):
    level: str = Field(default="INFO", validation_alias="REPORT_LOG_LEVEL")
    json_format: bool = Field(default=True, validation_alias="REPORT_LOG_JSON")
