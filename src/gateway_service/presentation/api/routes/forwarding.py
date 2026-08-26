from typing import Final

from fastapi import Request, Response

from gateway_service.application.interactors.forward_request import ForwardRequestData
from gateway_service.application.interfaces.proxy_client import ProxyResponse


METHODS: Final[list[str]] = ["GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS"]


async def to_request_data(request: Request, upstream_path: str) -> ForwardRequestData:
    return ForwardRequestData(
        method=request.method,
        path=upstream_path,
        params=list(request.query_params.multi_items()),
        headers=list(request.headers.items()),
        content=await request.body(),
    )


def to_response(proxy_response: ProxyResponse) -> Response:
    return Response(
        content=proxy_response.content,
        status_code=proxy_response.status_code,
        headers=dict(proxy_response.headers),
    )
