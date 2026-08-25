from abc import abstractmethod
from typing import Protocol

from report_service.application.dto.enums import ContentType
from report_service.application.dto.file import StoredFileDTO
from report_service.application.types import FileContent, FileName


class IStorageClient(Protocol):
    @abstractmethod
    async def save_file(
        self,
        name: FileName,
        content: FileContent,
        content_type: ContentType,
    ) -> StoredFileDTO: ...
