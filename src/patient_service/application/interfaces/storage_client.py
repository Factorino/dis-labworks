from abc import abstractmethod
from typing import Protocol

from patient_service.application.dto.storage import ReportFileResponse, ReportFilesResponse


class IStorageClient(Protocol):
    @abstractmethod
    async def list_files(self) -> ReportFilesResponse: ...

    @abstractmethod
    async def get_file(self, name: str) -> ReportFileResponse: ...
