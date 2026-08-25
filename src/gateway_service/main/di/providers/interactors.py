from dishka import BaseScope, Provider, Scope, provide

from gateway_service.application.interactors.forward_request import (
    PatientForwardRequest,
    ReportForwardRequest,
)
from gateway_service.application.interfaces.proxy_client import (
    IPatientServiceClient,
    IReportServiceClient,
)


class InteractorsProvider(Provider):
    scope: BaseScope | None = Scope.REQUEST

    @provide
    def patient_forward_request(self, client: IPatientServiceClient) -> PatientForwardRequest:
        return PatientForwardRequest(client)

    @provide
    def report_forward_request(self, client: IReportServiceClient) -> ReportForwardRequest:
        return ReportForwardRequest(client)
