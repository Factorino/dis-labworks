from dishka import BaseScope, Provider, Scope, provide

from gateway_service.application.interactors.forward_request import PatientForwardRequest
from gateway_service.application.interfaces.proxy_client import IPatientServiceClient


class InteractorsProvider(Provider):
    scope: BaseScope | None = Scope.REQUEST

    @provide
    def patient_forward_request(self, client: IPatientServiceClient) -> PatientForwardRequest:
        return PatientForwardRequest(client)
