from typing import override

from patient_service.application.dto.report import PatientsStatusSummaryResponse
from patient_service.application.interfaces.auth import IIdentityProvider
from patient_service.application.interfaces.interactor import Interactor
from patient_service.application.interfaces.report_client import IReportClient


class PatientsStatusSummary(Interactor[None, PatientsStatusSummaryResponse]):
    def __init__(
        self,
        identity_provider: IIdentityProvider,
        report_client: IReportClient,
    ) -> None:
        self._idp: IIdentityProvider = identity_provider
        self._client: IReportClient = report_client

    @override
    async def execute(self, request: None = None) -> PatientsStatusSummaryResponse:
        await self._idp.get_user()

        return await self._client.patients_status_summary()
