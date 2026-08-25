from datetime import datetime

from storage_service.domain.entities.base import Entity, entity
from storage_service.domain.enums import ContentType
from storage_service.domain.types import FileSize
from storage_service.domain.value_objects.file_name import FileName


__all__: list[str] = ["FileName", "StoredFile"]


@entity
class StoredFile(Entity[FileName]):
    size: FileSize
    content_type: ContentType
    created_at: datetime

    @property
    def name(self) -> FileName:
        return self.id
