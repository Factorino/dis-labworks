from datetime import UTC, datetime
from typing import Any, ClassVar, override
from uuid import uuid4

from aio_pika import DeliveryMode, Message
from aio_pika.abc import AbstractExchange
from aio_pika.exceptions import CONNECTION_EXCEPTIONS
import structlog

from report_service.application.dto.enums import ContentType
from report_service.application.errors.broker import ReportPublishError
from report_service.application.interfaces.report_publisher import IReportPublisher
from report_service.application.types import FileContent, FileName


_logger: structlog.stdlib.BoundLogger = structlog.stdlib.get_logger(__name__)


class AioPikaReportPublisher(IReportPublisher):
    _FILE_NAME_HEADER: ClassVar[str] = "file_name"
    _TRACE_ID_HEADER: ClassVar[str] = "trace_id"
    _TRACE_ID_KEY: ClassVar[str] = "trace_id"

    def __init__(self, exchange: AbstractExchange, routing_key: str, timeout: float) -> None:
        self._exchange: AbstractExchange = exchange
        self._routing_key: str = routing_key
        self._timeout: float = timeout

    @override
    async def publish(
        self,
        name: FileName,
        content: FileContent,
        content_type: ContentType,
    ) -> None:
        message = Message(
            body=content,
            content_type=content_type.value,
            message_id=uuid4().hex,
            timestamp=datetime.now(tz=UTC),
            delivery_mode=DeliveryMode.PERSISTENT,
            headers=self._build_headers(name),
        )

        try:
            await self._exchange.publish(message, self._routing_key, timeout=self._timeout)
        except CONNECTION_EXCEPTIONS as exc:
            raise ReportPublishError(file_name=name, reason=str(exc)) from exc

        await _logger.ainfo(
            "broker.published",
            file_name=name,
            size=len(content),
            exchange=self._exchange.name,
            routing_key=self._routing_key,
        )

    def _build_headers(self, name: FileName) -> dict[str, Any]:
        headers: dict[str, Any] = {self._FILE_NAME_HEADER: name}

        trace_id: Any = structlog.contextvars.get_contextvars().get(self._TRACE_ID_KEY)
        if trace_id is not None:
            headers[self._TRACE_ID_HEADER] = str(trace_id)

        return headers
