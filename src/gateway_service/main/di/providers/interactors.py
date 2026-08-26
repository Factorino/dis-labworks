from dishka import BaseScope, Provider, Scope, provide

from gateway_service.application.interactors.forward_request import (
    AuthForwardRequest,
    PatientForwardRequest,
)
from gateway_service.application.interfaces.auth import IIdentityProvider
from gateway_service.application.interfaces.proxy_client import (
    IAuthServiceClient,
    IPatientServiceClient,
)


class InteractorsProvider(Provider):
    scope: BaseScope | None = Scope.REQUEST

    @provide
    def patient_forward_request(
        self,
        client: IPatientServiceClient,
        identity_provider: IIdentityProvider,
    ) -> PatientForwardRequest:
        return PatientForwardRequest(client, identity_provider)

    @provide
    def auth_forward_request(self, client: IAuthServiceClient) -> AuthForwardRequest:
        return AuthForwardRequest(client)
