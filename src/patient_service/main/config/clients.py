from pydantic import Field

from patient_service.main.config.base import BaseConfig


class ClientsConfig(BaseConfig):
    report_service_url: str = Field(
        default="http://report-service:8001",
        validation_alias="PATIENT_REPORT_SERVICE_URL",
    )
    storage_service_url: str = Field(
        default="http://storage-service:8002",
        validation_alias="PATIENT_STORAGE_SERVICE_URL",
    )
    timeout: float = Field(default=5.0, validation_alias="PATIENT_CLIENT_TIMEOUT")
