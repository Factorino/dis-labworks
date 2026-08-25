from pydantic import Field

from patient_service.main.config.base import BaseConfig


class LoggingConfig(BaseConfig):
    level: str = Field(default="INFO", validation_alias="PATIENT_LOG_LEVEL")
    json_format: bool = Field(default=True, validation_alias="PATIENT_LOG_JSON")
