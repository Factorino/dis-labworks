from dishka import BaseScope, Provider, Scope, provide

from patient_service.application.interfaces.report_client import IReportClient
from patient_service.infrastructure.clients.http.base import ReportServiceHttpClient
from patient_service.infrastructure.clients.http.report_client import HttpReportClient


class ClientsProvider(Provider):
    scope: BaseScope | None = Scope.APP

    @provide
    def report_client(self, http_client: ReportServiceHttpClient) -> IReportClient:
        return HttpReportClient(http_client)
