from aio_pika.abc import AbstractExchange
from dishka import BaseScope, Provider, Scope, provide

from report_service.application.interfaces.report_publisher import IReportPublisher
from report_service.infrastructure.broker.publisher import AioPikaReportPublisher
from report_service.main.config.broker import BrokerConfig


class PublishersProvider(Provider):
    scope: BaseScope | None = Scope.APP

    @provide
    def report_publisher(
        self, exchange: AbstractExchange, config: BrokerConfig
    ) -> IReportPublisher:
        return AioPikaReportPublisher(exchange, config.routing_key, config.publish_timeout)
