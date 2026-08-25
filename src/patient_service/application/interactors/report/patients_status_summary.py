from typing import override

from patient_service.application.dto.report import PatientsStatusSummaryResponse
from patient_service.application.interfaces.interactor import Interactor
from patient_service.application.interfaces.report_client import IReportClient


class PatientsStatusSummary(Interactor[None, PatientsStatusSummaryResponse]):
    def __init__(self, report_client: IReportClient) -> None:
        self._client: IReportClient = report_client

    @override
    async def execute(self, request: None = None) -> PatientsStatusSummaryResponse:
        return await self._client.patients_status_summary()
