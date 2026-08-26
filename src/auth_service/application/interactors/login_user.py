from typing import TYPE_CHECKING, override

from auth_service.application.dto.base import DTO
from auth_service.application.dto.views.user import UserView
from auth_service.application.errors.auth import InvalidCredentialsError
from auth_service.application.interfaces.auth.jwt_provider import IJWTProvider, TokenPayload
from auth_service.application.interfaces.auth.password_hasher import IPasswordHasher
from auth_service.application.interfaces.interactor import Interactor
from auth_service.application.interfaces.user_repository import IUserRepository
from auth_service.domain.errors.base import ValidationError
from auth_service.domain.value_objects.plain_password import PlainPassword
from auth_service.domain.value_objects.username import Username


if TYPE_CHECKING:
    from auth_service.domain.entities.user import User


class LoginUserRequest(DTO):
    username: str
    password: str


class LoginUserResponse(DTO):
    access_token: str
    refresh_token: str
    token_type: str = "Bearer"  # noqa: S105
    user: UserView


class LoginUser(Interactor[LoginUserRequest, LoginUserResponse]):
    def __init__(
        self,
        user_repository: IUserRepository,
        password_hasher: IPasswordHasher,
        jwt_provider: IJWTProvider,
    ) -> None:
        self._repo: IUserRepository = user_repository
        self._hasher: IPasswordHasher = password_hasher
        self._jwt: IJWTProvider = jwt_provider

    @override
    async def execute(self, request: LoginUserRequest) -> LoginUserResponse:
        # Malformed credentials must not be distinguishable from wrong ones,
        # so validation errors collapse into the same InvalidCredentialsError.
        try:
            username = Username(value=request.username)
            password = PlainPassword(value=request.password)
        except ValidationError as e:
            raise InvalidCredentialsError from e

        user: User | None = await self._repo.find_by_username(username)
        if user is None or not self._hasher.verify(password, user.password_hash):
            raise InvalidCredentialsError

        payload = TokenPayload(sub=user.id, username=str(user.username))
        return LoginUserResponse(
            access_token=self._jwt.issue_access_token(payload),
            refresh_token=self._jwt.issue_refresh_token(payload),
            user=UserView.from_domain(user),
        )
