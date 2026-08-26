from typing import override

import structlog

from auth_service.application.errors.auth import (
    InvalidTokenError,
    MissingCredentialsError,
    UnknownUserError,
)
from auth_service.application.interfaces.auth.identity_provider import IIdentityProvider
from auth_service.application.interfaces.auth.jwt_provider import (
    IJWTProvider,
    Token,
    TokenData,
    TokenType,
)
from auth_service.application.interfaces.user_repository import IUserRepository
from auth_service.domain.entities.user import User


class HTTPIdentityProvider(IIdentityProvider):
    def __init__(
        self,
        authorization: str | None,
        scheme: str,
        jwt_provider: IJWTProvider,
        user_repository: IUserRepository,
    ) -> None:
        self._authorization: str | None = authorization
        self._scheme: str = scheme
        self._jwt_provider: IJWTProvider = jwt_provider
        self._user_repository: IUserRepository = user_repository
        self._user: User | None = None

    @override
    async def get_current_user(self) -> User:
        if self._user is None:
            self._user = await self._resolve_user()
            # Every log line for the rest of the request carries the caller, next
            # to the trace id bound by TracingMiddleware.
            structlog.contextvars.bind_contextvars(user_id=str(self._user.id))

        return self._user

    async def _resolve_user(self) -> User:
        token_data: TokenData = self._jwt_provider.decode_token(self._token)

        if token_data.type != TokenType.ACCESS:
            raise InvalidTokenError(reason=f"expected token type '{TokenType.ACCESS}'")

        user: User | None = await self._user_repository.find_by_id(token_data.sub)
        if user is None:
            raise UnknownUserError

        return user

    @property
    def _token(self) -> Token:
        prefix: str = f"{self._scheme} "
        if self._authorization is None or not self._authorization.startswith(prefix):
            raise MissingCredentialsError(scheme=self._scheme)

        return Token(self._authorization.removeprefix(prefix).strip())
