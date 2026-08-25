from abc import abstractmethod
from typing import Protocol

from report_service.application.dto.enums import ContentType
from report_service.application.types import FileContent, FileName


class IReportPublisher(Protocol):
    @abstractmethod
    async def publish(
        self,
        name: FileName,
        content: FileContent,
        content_type: ContentType,
    ) -> None: ...
