from datetime import UTC, datetime
from typing import TYPE_CHECKING, ClassVar, override
from uuid import uuid4

import structlog

from report_service.application.dto.base import DTO
from report_service.application.dto.enums import ContentType
from report_service.application.interfaces.interactor import Interactor
from report_service.application.interfaces.patient_reader import IPatientReader
from report_service.application.interfaces.report_publisher import IReportPublisher
from report_service.application.interfaces.report_serializer import IReportSerializer
from report_service.application.types import FileContent, FileName, FileSize


if TYPE_CHECKING:
    from report_service.application.dto.report import PatientsReportResponse


_logger: structlog.stdlib.BoundLogger = structlog.stdlib.get_logger(__name__)


class ExportPatientsReportResponse(DTO):
    file_name: str
    size: FileSize
    content_type: ContentType
    published_at: datetime


class ExportPatientsReport(Interactor[None, ExportPatientsReportResponse]):
    _FILE_NAME_PREFIX: ClassVar[str] = "patients-report"
    _TIMESTAMP_FORMAT: ClassVar[str] = "%Y%m%d-%H%M%S"
    _UNIQUE_SUFFIX_LENGTH: ClassVar[int] = 8

    def __init__(
        self,
        patient_reader: IPatientReader,
        report_serializer: IReportSerializer,
        report_publisher: IReportPublisher,
    ) -> None:
        self._reader: IPatientReader = patient_reader
        self._serializer: IReportSerializer = report_serializer
        self._publisher: IReportPublisher = report_publisher

    @override
    async def execute(self, request: None = None) -> ExportPatientsReportResponse:
        report: PatientsReportResponse = await self._reader.list_patients()
        content: FileContent = self._serializer.serialize(report)
        file_name: FileName = self._build_file_name()

        await _logger.ainfo(
            "report.serialized",
            file_name=file_name,
            patients=len(report.patients),
            size=len(content),
        )

        content_type: ContentType = self._serializer.content_type
        await self._publisher.publish(file_name, content, content_type)

        return ExportPatientsReportResponse(
            file_name=file_name,
            size=FileSize(len(content)),
            content_type=content_type,
            published_at=datetime.now(tz=UTC),
        )

    def _build_file_name(self) -> FileName:
        timestamp: str = datetime.now(tz=UTC).strftime(self._TIMESTAMP_FORMAT)
        unique_suffix: str = uuid4().hex[: self._UNIQUE_SUFFIX_LENGTH]
        return FileName(
            f"{self._FILE_NAME_PREFIX}-{timestamp}-{unique_suffix}"
            f".{self._serializer.file_extension}"
        )
