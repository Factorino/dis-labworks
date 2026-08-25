from pydantic import Field

from storage_service.main.config.base import BaseConfig


class BrokerConfig(BaseConfig):
    url: str = Field(
        default="amqp://guest:guest@rabbitmq:5672/",
        validation_alias="STORAGE_BROKER_URL",
    )
    exchange: str = "dis.reports"
    dead_letter_exchange: str = "dis.reports.dlx"
    queue: str = "storage.report-files"
    dead_letter_queue: str = "storage.report-files.dlq"
    routing_key: str = "report.file.created"
    prefetch_count: int = 10
    delivery_limit: int = 3
