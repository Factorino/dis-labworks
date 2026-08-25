from typing import override

from patient_service.application.dto.report import (
    PatientsReportResponse,
    PatientsStatusSummaryResponse,
)
from patient_service.application.interfaces.report_client import IReportClient
from patient_service.infrastructure.clients.http.base import ReportServiceHttpClient


class HttpReportClient(IReportClient):
    def __init__(self, client: ReportServiceHttpClient) -> None:
        self._client: ReportServiceHttpClient = client

    @override
    async def list_patients_report(self) -> PatientsReportResponse:
        response = await self._client.get("/reports/patients")
        response.raise_for_status()
        return PatientsReportResponse.model_validate(response.json())

    @override
    async def patients_status_summary(self) -> PatientsStatusSummaryResponse:
        response = await self._client.get("/reports/patients/summary")
        response.raise_for_status()
        return PatientsStatusSummaryResponse.model_validate(response.json())
