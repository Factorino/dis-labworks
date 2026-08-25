from dishka import BaseScope, Provider, Scope, provide

from gateway_service.application.interfaces.proxy_client import (
    IPatientServiceClient,
    IReportServiceClient,
)
from gateway_service.infrastructure.clients.http.base import (
    PatientServiceHttpClient,
    ReportServiceHttpClient,
)
from gateway_service.infrastructure.clients.http.proxy_client import HttpProxyClient


class ClientsProvider(Provider):
    scope: BaseScope | None = Scope.APP

    @provide
    def patient_service_client(
        self, http_client: PatientServiceHttpClient
    ) -> IPatientServiceClient:
        return HttpProxyClient(http_client)

    @provide
    def report_service_client(self, http_client: ReportServiceHttpClient) -> IReportServiceClient:
        return HttpProxyClient(http_client)
