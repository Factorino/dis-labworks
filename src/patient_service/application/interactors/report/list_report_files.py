from typing import override

from patient_service.application.dto.storage import ReportFilesResponse
from patient_service.application.interfaces.auth import IIdentityProvider
from patient_service.application.interfaces.interactor import Interactor
from patient_service.application.interfaces.storage_client import IStorageClient


class ListReportFiles(Interactor[None, ReportFilesResponse]):
    def __init__(
        self,
        identity_provider: IIdentityProvider,
        storage_client: IStorageClient,
    ) -> None:
        self._idp: IIdentityProvider = identity_provider
        self._client: IStorageClient = storage_client

    @override
    async def execute(self, request: None = None) -> ReportFilesResponse:
        await self._idp.get_user()

        return await self._client.list_files()
