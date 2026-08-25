from abc import abstractmethod
from typing import Protocol

from report_service.application.dto.report import (
    PatientsReportResponse,
    PatientsStatusSummaryResponse,
)


class IPatientReader(Protocol):
    @abstractmethod
    async def list_patients(self) -> PatientsReportResponse: ...

    @abstractmethod
    async def count_by_status(self) -> PatientsStatusSummaryResponse: ...
