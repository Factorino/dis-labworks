from typing import override

from patient_service.application.dto.base import DTO
from patient_service.application.dto.storage import ReportFileResponse
from patient_service.application.interfaces.auth import IIdentityProvider
from patient_service.application.interfaces.interactor import Interactor
from patient_service.application.interfaces.storage_client import IStorageClient


class GetReportFileRequest(DTO):
    name: str


class GetReportFile(Interactor[GetReportFileRequest, ReportFileResponse]):
    def __init__(
        self,
        identity_provider: IIdentityProvider,
        storage_client: IStorageClient,
    ) -> None:
        self._idp: IIdentityProvider = identity_provider
        self._client: IStorageClient = storage_client

    @override
    async def execute(self, request: GetReportFileRequest) -> ReportFileResponse:
        await self._idp.get_user()

        return await self._client.get_file(request.name)
