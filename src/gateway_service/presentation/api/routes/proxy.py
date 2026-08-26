from dishka.integrations.fastapi import DishkaRoute, FromDishka
from fastapi import APIRouter, Request, Response

from gateway_service.application.interactors.forward_request import PatientForwardRequest
from gateway_service.presentation.api.routes.forwarding import (
    METHODS,
    to_request_data,
    to_response,
)


patients_router = APIRouter(prefix="/patients", tags=["Patients"], route_class=DishkaRoute)


@patients_router.api_route("", methods=METHODS, include_in_schema=False)
async def proxy_patients_root(
    request: Request, interactor: FromDishka[PatientForwardRequest]
) -> Response:
    return to_response(await interactor.execute(await to_request_data(request, "/patients")))


@patients_router.api_route("/{path:path}", methods=METHODS, include_in_schema=False)
async def proxy_patients(
    path: str, request: Request, interactor: FromDishka[PatientForwardRequest]
) -> Response:
    return to_response(
        await interactor.execute(await to_request_data(request, f"/patients/{path}"))
    )
