from abc import abstractmethod
from typing import Protocol

from report_service.application.dto.enums import ContentType
from report_service.application.dto.report import PatientsReportResponse
from report_service.application.types import FileContent


class IReportSerializer(Protocol):
    @property
    @abstractmethod
    def content_type(self) -> ContentType: ...

    @property
    @abstractmethod
    def file_extension(self) -> str: ...

    @abstractmethod
    def serialize(self, report: PatientsReportResponse) -> FileContent: ...
