from typing import Annotated

from dishka.integrations.fastapi import DishkaRoute, FromDishka
from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm

from auth_service.application.dto.views.user import UserView
from auth_service.application.interactors.get_me import GetMe, GetMeResponse
from auth_service.application.interactors.login_user import (
    LoginUser,
    LoginUserRequest,
    LoginUserResponse,
)
from auth_service.application.interactors.refresh_token import (
    RefreshToken,
    RefreshTokenRequest,
    RefreshTokenResponse,
)
from auth_service.application.interactors.register_user import (
    RegisterUser,
    RegisterUserRequest,
    RegisterUserResponse,
)
from auth_service.presentation.api.dependencies.auth import BearerToken


router = APIRouter(prefix="/auth", tags=["Authentication"], route_class=DishkaRoute)


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(
    request: RegisterUserRequest,
    interactor: FromDishka[RegisterUser],
) -> RegisterUserResponse:
    return await interactor.execute(request)


@router.post("/login")
async def login(
    form: Annotated[OAuth2PasswordRequestForm, Depends()],
    interactor: FromDishka[LoginUser],
) -> LoginUserResponse:
    request = LoginUserRequest(username=form.username, password=form.password)
    return await interactor.execute(request)


@router.post("/refresh")
async def refresh(
    request: RefreshTokenRequest,
    interactor: FromDishka[RefreshToken],
) -> RefreshTokenResponse:
    return await interactor.execute(request)


@router.get("/me")
async def get_me(interactor: FromDishka[GetMe], _token: BearerToken) -> UserView:
    response: GetMeResponse = await interactor.execute()
    return response.user
