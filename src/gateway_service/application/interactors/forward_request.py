from dataclasses import dataclass
from typing import override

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


class PatientForwardRequest(ForwardRequest):
    pass


class ReportForwardRequest(ForwardRequest):
    pass
