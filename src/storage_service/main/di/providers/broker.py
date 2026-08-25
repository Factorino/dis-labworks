from collections.abc import AsyncIterator

from aio_pika import connect_robust
from aio_pika.abc import AbstractRobustConnection
from dishka import BaseScope, Provider, Scope, provide

from storage_service.main.config.broker import BrokerConfig


class BrokerProvider(Provider):
    scope: BaseScope | None = Scope.APP

    @provide
    async def connection(self, config: BrokerConfig) -> AsyncIterator[AbstractRobustConnection]:
        connection: AbstractRobustConnection = await connect_robust(config.url)
        yield connection
        await connection.close()
