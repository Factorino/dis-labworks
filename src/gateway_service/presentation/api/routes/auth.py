from dishka.integrations.fastapi import DishkaRoute, FromDishka
from fastapi import APIRouter, Request, Response

from gateway_service.application.interactors.forward_request import AuthForwardRequest
from gateway_service.presentation.api.routes.forwarding import (
    METHODS,
    to_request_data,
    to_response,
)


auth_router = APIRouter(prefix="/auth", tags=["Authentication"], route_class=DishkaRoute)


@auth_router.api_route("/{path:path}", methods=METHODS, include_in_schema=False)
async def proxy_auth(
    path: str, request: Request, interactor: FromDishka[AuthForwardRequest]
) -> Response:
    return to_response(await interactor.execute(await to_request_data(request, f"/auth/{path}")))
