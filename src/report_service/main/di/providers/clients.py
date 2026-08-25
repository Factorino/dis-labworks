from dishka import BaseScope, Provider, Scope, provide

from report_service.application.interfaces.storage_client import IStorageClient
from report_service.infrastructure.clients.http.base import StorageServiceHttpClient
from report_service.infrastructure.clients.http.storage_client import HttpStorageClient


class ClientsProvider(Provider):
    scope: BaseScope | None = Scope.APP

    @provide
    def storage_client(self, http_client: StorageServiceHttpClient) -> IStorageClient:
        return HttpStorageClient(http_client)
