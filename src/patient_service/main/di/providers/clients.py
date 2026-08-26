from dishka import BaseScope, Provider, Scope, provide

from patient_service.application.interfaces.report_client import IReportClient
from patient_service.application.interfaces.storage_client import IStorageClient
from patient_service.infrastructure.clients.http.base import (
    ReportServiceHttpClient,
    StorageServiceHttpClient,
)
from patient_service.infrastructure.clients.http.report_client import HttpReportClient
from patient_service.infrastructure.clients.http.storage_client import HttpStorageClient


class ClientsProvider(Provider):
    scope: BaseScope | None = Scope.APP

    @provide
    def report_client(self, http_client: ReportServiceHttpClient) -> IReportClient:
        return HttpReportClient(http_client)

    @provide
    def storage_client(self, http_client: StorageServiceHttpClient) -> IStorageClient:
        return HttpStorageClient(http_client)
