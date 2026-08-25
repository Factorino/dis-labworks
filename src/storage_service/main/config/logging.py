from pydantic import Field

from storage_service.main.config.base import BaseConfig


class LoggingConfig(BaseConfig):
    level: str = Field(default="INFO", validation_alias="STORAGE_LOG_LEVEL")
    json_format: bool = Field(default=True, validation_alias="STORAGE_LOG_JSON")
