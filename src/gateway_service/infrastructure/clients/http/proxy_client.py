from typing import Final, override

import httpx

from gateway_service.application.interfaces.proxy_client import IProxyClient, ProxyResponse


_HOP_BY_HOP_HEADERS: Final[frozenset[str]] = frozenset(
    {
        "connection",
        "keep-alive",
        "proxy-authenticate",
        "proxy-authorization",
        "te",
        "trailers",
        "transfer-encoding",
        "upgrade",
        "content-length",
        "host",
    }
)


def _strip_hop_by_hop(headers: list[tuple[str, str]]) -> list[tuple[str, str]]:
    return [(name, value) for name, value in headers if name.lower() not in _HOP_BY_HOP_HEADERS]


class HttpProxyClient(IProxyClient):
    def __init__(self, client: httpx.AsyncClient) -> None:
        self._client: httpx.AsyncClient = client

    @override
    async def forward(
        self,
        method: str,
        path: str,
        params: list[tuple[str, str]],
        headers: list[tuple[str, str]],
        content: bytes,
    ) -> ProxyResponse:
        response: httpx.Response = await self._client.request(
            method,
            path,
            params=tuple(params),
            headers=_strip_hop_by_hop(headers),
            content=content,
        )
        return ProxyResponse(
            status_code=response.status_code,
            headers=_strip_hop_by_hop(list(response.headers.items())),
            content=response.content,
        )
