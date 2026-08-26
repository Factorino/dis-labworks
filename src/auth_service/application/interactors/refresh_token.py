from typing import TYPE_CHECKING, override

from auth_service.application.dto.base import DTO
from auth_service.application.dto.views.user import UserView
from auth_service.application.errors.auth import InvalidTokenError, UnknownUserError
from auth_service.application.interfaces.auth.jwt_provider import (
    IJWTProvider,
    Token,
    TokenData,
    TokenPayload,
    TokenType,
)
from auth_service.application.interfaces.interactor import Interactor
from auth_service.application.interfaces.user_repository import IUserRepository


if TYPE_CHECKING:
    from auth_service.domain.entities.user import User


class RefreshTokenRequest(DTO):
    refresh_token: str


class RefreshTokenResponse(DTO):
    access_token: str
    refresh_token: str
    token_type: str = "Bearer"  # noqa: S105
    user: UserView


class RefreshToken(Interactor[RefreshTokenRequest, RefreshTokenResponse]):
    def __init__(
        self,
        user_repository: IUserRepository,
        jwt_provider: IJWTProvider,
    ) -> None:
        self._repo: IUserRepository = user_repository
        self._jwt: IJWTProvider = jwt_provider

    @override
    async def execute(self, request: RefreshTokenRequest) -> RefreshTokenResponse:
        token_data: TokenData = self._jwt.decode_token(Token(request.refresh_token))

        if token_data.type != TokenType.REFRESH:
            raise InvalidTokenError(reason=f"expected token type '{TokenType.REFRESH}'")

        user: User | None = await self._repo.find_by_id(token_data.sub)
        if user is None:
            raise UnknownUserError

        payload = TokenPayload(sub=user.id, username=str(user.username))
        return RefreshTokenResponse(
            access_token=self._jwt.issue_access_token(payload),
            refresh_token=self._jwt.issue_refresh_token(payload),
            user=UserView.from_domain(user),
        )
