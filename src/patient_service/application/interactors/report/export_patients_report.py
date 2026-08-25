from typing import override

from patient_service.application.dto.report import ExportPatientsReportResponse
from patient_service.application.interfaces.interactor import Interactor
from patient_service.application.interfaces.report_client import IReportClient


class ExportPatientsReport(Interactor[None, ExportPatientsReportResponse]):
    def __init__(self, report_client: IReportClient) -> None:
        self._client: IReportClient = report_client

    @override
    async def execute(self, request: None = None) -> ExportPatientsReportResponse:
        return await self._client.export_patients_report()
