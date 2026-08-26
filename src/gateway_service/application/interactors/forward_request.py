from dataclasses import dataclass
from typing import override

from gateway_service.application.interfaces.auth import IIdentityProvider
from gateway_service.application.interfaces.interactor import Interactor
from gateway_service.application.interfaces.proxy_client import IProxyClient, ProxyResponse


@dataclass(frozen=True, slots=True)
class ForwardRequestData:
    method: str
    path: str
    params: list[tuple[str, str]]
    headers: list[tuple[str, str]]
    content: bytes


class ForwardRequest(Interactor[ForwardRequestData, ProxyResponse]):
    def __init__(self, client: IProxyClient) -> None:
        self._client: IProxyClient = client

    @override
    async def execute(self, request: ForwardRequestData) -> ProxyResponse:
        return await self._client.forward(
            method=request.method,
            path=request.path,
            params=request.params,
            headers=request.headers,
            content=request.content,
        )


class AuthenticatedForwardRequest(ForwardRequest):
    def __init__(self, client: IProxyClient, identity_provider: IIdentityProvider) -> None:
        super().__init__(client)
        self._idp: IIdentityProvider = identity_provider

    @override
    async def execute(self, request: ForwardRequestData) -> ProxyResponse:
        # The gateway is the outermost door: an anonymous request never reaches
        # the upstream service. Its Authorization header travels on, and
        # patient-service verifies the token again on its own.
        await self._idp.get_user()

        return await super().execute(request)


class PatientForwardRequest(AuthenticatedForwardRequest):
    pass


# Deliberately unauthenticated: this is the only branch that must stay reachable
# without a token, otherwise nobody could ever obtain one.
class AuthForwardRequest(ForwardRequest):
    pass
