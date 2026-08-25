from datetime import datetime
from typing import Self

from storage_service.application.dto.base import DTO
from storage_service.domain.entities.stored_file import StoredFile
from storage_service.domain.enums import ContentType
from storage_service.domain.types import FileSize


class StoredFileView(DTO):
    name: str
    size: FileSize
    content_type: ContentType
    created_at: datetime

    @classmethod
    def from_domain(cls, stored_file: StoredFile) -> Self:
        return cls(
            name=str(stored_file.name),
            size=stored_file.size,
            content_type=stored_file.content_type,
            created_at=stored_file.created_at,
        )
