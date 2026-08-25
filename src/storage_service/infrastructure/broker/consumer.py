from typing import TYPE_CHECKING, Any, ClassVar

from aio_pika import ExchangeType
from aio_pika.abc import (
    AbstractChannel,
    AbstractIncomingMessage,
    AbstractQueue,
    AbstractRobustConnection,
)
from dishka import AsyncContainer
import structlog

from storage_service.application.interactors.save_file import SaveFile, SaveFileRequest
from storage_service.domain.errors.base import ValidationError
from storage_service.domain.types import FileContent
from storage_service.main.config.broker import BrokerConfig


if TYPE_CHECKING:
    from aio_pika.abc import AbstractExchange


_logger: structlog.stdlib.BoundLogger = structlog.stdlib.get_logger(__name__)


class ReportFileConsumer:
    _FILE_NAME_HEADER: ClassVar[str] = "file_name"
    _TRACE_ID_HEADER: ClassVar[str] = "trace_id"
    _QUEUE_TYPE: ClassVar[str] = "quorum"

    def __init__(
        self,
        connection: AbstractRobustConnection,
        container: AsyncContainer,
        config: BrokerConfig,
    ) -> None:
        self._connection: AbstractRobustConnection = connection
        self._container: AsyncContainer = container
        self._config: BrokerConfig = config
        self._channel: AbstractChannel | None = None

    async def start(self) -> None:
        channel: AbstractChannel = await self._connection.channel()
        await channel.set_qos(prefetch_count=self._config.prefetch_count)

        queue: AbstractQueue = await self._declare_topology(channel)
        await queue.consume(self._on_message)
        self._channel = channel

        await _logger.ainfo("broker.consumer_started", queue=self._config.queue)

    async def stop(self) -> None:
        if self._channel is not None:
            await self._channel.close()
            self._channel = None

    async def _declare_topology(self, channel: AbstractChannel) -> AbstractQueue:
        exchange: AbstractExchange = await channel.declare_exchange(
            self._config.exchange,
            ExchangeType.TOPIC,
            durable=True,
        )
        dead_letter_exchange: AbstractExchange = await channel.declare_exchange(
            self._config.dead_letter_exchange,
            ExchangeType.FANOUT,
            durable=True,
        )

        dead_letter_queue: AbstractQueue = await channel.declare_queue(
            self._config.dead_letter_queue,
            durable=True,
        )
        await dead_letter_queue.bind(dead_letter_exchange)

        queue: AbstractQueue = await channel.declare_queue(
            self._config.queue,
            durable=True,
            arguments={
                "x-queue-type": self._QUEUE_TYPE,
                "x-dead-letter-exchange": self._config.dead_letter_exchange,
                "x-delivery-limit": self._config.delivery_limit,
            },
        )
        await queue.bind(exchange, self._config.routing_key)

        return queue

    async def _on_message(self, message: AbstractIncomingMessage) -> None:
        trace_id: str = self._header(message, self._TRACE_ID_HEADER)

        with structlog.contextvars.bound_contextvars(trace_id=trace_id):
            await self._handle(message)

    async def _handle(self, message: AbstractIncomingMessage) -> None:
        file_name: str = self._header(message, self._FILE_NAME_HEADER)
        await _logger.ainfo(
            "broker.consumed",
            file_name=file_name,
            size=len(message.body),
            queue=self._config.queue,
        )

        try:
            await self._save(file_name, FileContent(message.body))
        except ValidationError:
            # A malformed message will never become valid — straight to the dead letter queue.
            await _logger.aexception("broker.message_rejected", file_name=file_name)
            await message.reject(requeue=False)
        except Exception:  # noqa: BLE001 — any failure must not kill the consumer
            await _logger.aexception("broker.message_failed", file_name=file_name)
            await message.nack(requeue=True)
        else:
            await message.ack()

    async def _save(self, file_name: str, content: FileContent) -> None:
        async with self._container() as request_container:
            interactor: SaveFile = await request_container.get(SaveFile)
            await interactor.execute(SaveFileRequest(name=file_name, content=content))

    def _header(self, message: AbstractIncomingMessage, name: str) -> str:
        value: Any = message.headers.get(name)
        return str(value) if value is not None else ""
