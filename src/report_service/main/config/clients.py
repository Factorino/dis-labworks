from pydantic import Field

from report_service.main.config.base import BaseConfig


class ClientsConfig(BaseConfig):
    storage_service_url: str = Field(
        default="http://storage-service:8002",
        validation_alias="REPORT_STORAGE_SERVICE_URL",
    )
    timeout: float = Field(default=5.0, validation_alias="REPORT_CLIENT_TIMEOUT")
