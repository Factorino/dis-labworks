from datetime import datetime

from patient_service.application.dto.base import DTO
from patient_service.application.dto.enums import ContentType
from patient_service.application.types import FileContent, FileSize


class StoredFileView(DTO):
    name: str
    size: FileSize
    content_type: ContentType
    created_at: datetime


class ReportFilesResponse(DTO):
    files: list[StoredFileView]


class ReportFileResponse(DTO):
    name: str
    size: FileSize
    content_type: ContentType
    content: FileContent
