from pydantic import Field

from gateway_service.main.config.base import BaseConfig


class LoggingConfig(BaseConfig):
    level: str = Field(default="INFO", validation_alias="GATEWAY_LOG_LEVEL")
    json_format: bool = Field(default=True, validation_alias="GATEWAY_LOG_JSON")
