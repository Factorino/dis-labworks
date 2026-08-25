from abc import abstractmethod
from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True, slots=True)
class ProxyResponse:
    status_code: int
    headers: list[tuple[str, str]]
    content: bytes


class IProxyClient(Protocol):
    @abstractmethod
    async def forward(
        self,
        method: str,
        path: str,
        params: list[tuple[str, str]],
        headers: list[tuple[str, str]],
        content: bytes,
    ) -> ProxyResponse: ...


class IPatientServiceClient(IProxyClient, Protocol):
    pass


class IReportServiceClient(IProxyClient, Protocol):
    pass
