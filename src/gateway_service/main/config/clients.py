from pydantic import Field

from gateway_service.main.config.base import BaseConfig


class ClientsConfig(BaseConfig):
    patient_service_url: str = Field(
        default="http://patient-service:8000",
        validation_alias="GATEWAY_PATIENT_SERVICE_URL",
    )
    report_service_url: str = Field(
        default="http://report-service:8001",
        validation_alias="GATEWAY_REPORT_SERVICE_URL",
    )
    timeout: float = Field(default=5.0, validation_alias="GATEWAY_CLIENT_TIMEOUT")
