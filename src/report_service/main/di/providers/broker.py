from collections.abc import AsyncIterator

from aio_pika import ExchangeType, connect_robust
from aio_pika.abc import AbstractChannel, AbstractExchange, AbstractRobustConnection
from dishka import BaseScope, Provider, Scope, provide

from report_service.main.config.broker import BrokerConfig


class BrokerProvider(Provider):
    scope: BaseScope | None = Scope.APP

    @provide
    async def connection(self, config: BrokerConfig) -> AsyncIterator[AbstractRobustConnection]:
        connection: AbstractRobustConnection = await connect_robust(config.url)
        yield connection
        await connection.close()

    @provide
    async def channel(
        self, connection: AbstractRobustConnection
    ) -> AsyncIterator[AbstractChannel]:
        channel: AbstractChannel = await connection.channel()
        yield channel
        await channel.close()

    @provide
    async def exchange(self, channel: AbstractChannel, config: BrokerConfig) -> AbstractExchange:
        return await channel.declare_exchange(config.exchange, ExchangeType.TOPIC, durable=True)
