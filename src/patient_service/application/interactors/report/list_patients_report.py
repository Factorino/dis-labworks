from typing import override

from patient_service.application.dto.report import PatientsReportResponse
from patient_service.application.interfaces.interactor import Interactor
from patient_service.application.interfaces.report_client import IReportClient


class ListPatientsReport(Interactor[None, PatientsReportResponse]):
    def __init__(self, report_client: IReportClient) -> None:
        self._client: IReportClient = report_client

    @override
    async def execute(self, request: None = None) -> PatientsReportResponse:
        return await self._client.list_patients_report()
