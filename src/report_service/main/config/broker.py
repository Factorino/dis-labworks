from pydantic import Field

from report_service.main.config.base import BaseConfig


class BrokerConfig(BaseConfig):
    url: str = Field(
        default="amqp://guest:guest@rabbitmq:5672/",
        validation_alias="REPORT_BROKER_URL",
    )
    exchange: str = "dis.reports"
    routing_key: str = "report.file.created"
    publish_timeout: float = Field(default=5.0, validation_alias="REPORT_PUBLISH_TIMEOUT")
