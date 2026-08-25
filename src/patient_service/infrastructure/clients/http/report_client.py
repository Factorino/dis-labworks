from typing import ClassVar, override

import httpx

from patient_service.application.dto.report import (
    ExportPatientsReportResponse,
    PatientsReportResponse,
    PatientsStatusSummaryResponse,
)
from patient_service.application.errors.upstream import UpstreamServiceError
from patient_service.application.interfaces.report_client import IReportClient
from patient_service.infrastructure.clients.http.base import ReportServiceHttpClient


class HttpReportClient(IReportClient):
    _SERVICE_NAME: ClassVar[str] = "report-service"

    def __init__(self, client: ReportServiceHttpClient) -> None:
        self._client: ReportServiceHttpClient = client

    @override
    async def list_patients_report(self) -> PatientsReportResponse:
        response: httpx.Response = await self._request("GET", "/reports/patients")
        return PatientsReportResponse.model_validate(response.json())

    @override
    async def patients_status_summary(self) -> PatientsStatusSummaryResponse:
        response: httpx.Response = await self._request("GET", "/reports/patients/summary")
        return PatientsStatusSummaryResponse.model_validate(response.json())

    @override
    async def export_patients_report(self) -> ExportPatientsReportResponse:
        response: httpx.Response = await self._request("POST", "/reports/patients/export")
        return ExportPatientsReportResponse.model_validate(response.json())

    async def _request(self, method: str, path: str) -> httpx.Response:
        try:
            response: httpx.Response = await self._client.request(method, path)
            response.raise_for_status()
        except httpx.HTTPError as exc:
            raise UpstreamServiceError(service=self._SERVICE_NAME, reason=str(exc)) from exc

        return response
