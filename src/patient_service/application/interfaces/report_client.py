from abc import abstractmethod
from typing import Protocol

from patient_service.application.dto.report import (
    PatientsReportResponse,
    PatientsStatusSummaryResponse,
)


class IReportClient(Protocol):
    @abstractmethod
    async def list_patients_report(self) -> PatientsReportResponse: ...

    @abstractmethod
    async def patients_status_summary(self) -> PatientsStatusSummaryResponse: ...
