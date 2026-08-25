from datetime import datetime

from report_service.application.dto.base import DTO
from report_service.application.dto.enums import ContentType
from report_service.application.types import FileSize


class StoredFileDTO(DTO):
    name: str
    size: FileSize
    content_type: ContentType
    created_at: datetime


class SaveFileResponse(DTO):
    file: StoredFileDTO
