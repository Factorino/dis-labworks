from typing import Final

from dishka.integrations.fastapi import DishkaRoute, FromDishka
from fastapi import APIRouter, Request, Response

from gateway_service.application.interactors.forward_request import (
    ForwardRequestData,
    PatientForwardRequest,
    ReportForwardRequest,
)
from gateway_service.application.interfaces.proxy_client import ProxyResponse


_METHODS: Final[list[str]] = ["GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS"]


async def _request_data(request: Request, upstream_path: str) -> ForwardRequestData:
    return ForwardRequestData(
        method=request.method,
        path=upstream_path,
        params=list(request.query_params.multi_items()),
        headers=list(request.headers.items()),
        content=await request.body(),
    )


def _response(response: ProxyResponse) -> Response:
    return Response(
        content=response.content,
        status_code=response.status_code,
        headers=dict(response.headers),
    )


patients_router = APIRouter(prefix="/patients", tags=["Patients"], route_class=DishkaRoute)


@patients_router.api_route("", methods=_METHODS, include_in_schema=False)
async def proxy_patients_root(
    request: Request, interactor: FromDishka[PatientForwardRequest]
) -> Response:
    return _response(await interactor.execute(await _request_data(request, "/patients")))


@patients_router.api_route("/{path:path}", methods=_METHODS, include_in_schema=False)
async def proxy_patients(
    path: str, request: Request, interactor: FromDishka[PatientForwardRequest]
) -> Response:
    return _response(await interactor.execute(await _request_data(request, f"/patients/{path}")))


reports_router = APIRouter(prefix="/reports", tags=["Reports"], route_class=DishkaRoute)


@reports_router.api_route("/{path:path}", methods=_METHODS, include_in_schema=False)
async def proxy_reports(
    path: str, request: Request, interactor: FromDishka[ReportForwardRequest]
) -> Response:
    return _response(await interactor.execute(await _request_data(request, f"/reports/{path}")))
