from dishka import BaseScope, Provider, Scope, provide
from fastapi import Request

from auth_service.application.interfaces.auth.identity_provider import IIdentityProvider
from auth_service.application.interfaces.auth.jwt_provider import IJWTProvider
from auth_service.application.interfaces.auth.password_hasher import IPasswordHasher
from auth_service.application.interfaces.user_repository import IUserRepository
from auth_service.infrastructure.auth.identity_provider import HTTPIdentityProvider
from auth_service.infrastructure.auth.jwt_provider import PyJWTProvider
from auth_service.infrastructure.auth.password_hasher import BcryptPasswordHasher
from auth_service.main.config.jwt import JWTConfig


class AuthProvider(Provider):
    scope: BaseScope | None = Scope.APP

    @provide
    def password_hasher(self) -> IPasswordHasher:
        return BcryptPasswordHasher()

    @provide
    def jwt_provider(self, config: JWTConfig) -> IJWTProvider:
        return PyJWTProvider(
            private_key=config.private_key,
            public_key=config.public_key,
            algorithm=config.algorithm,
            access_ttl_minutes=config.access_ttl_minutes,
            refresh_ttl_minutes=config.refresh_ttl_minutes,
        )

    @provide(scope=Scope.REQUEST)
    def identity_provider(
        self,
        request: Request,
        config: JWTConfig,
        jwt_provider: IJWTProvider,
        user_repository: IUserRepository,
    ) -> IIdentityProvider:
        return HTTPIdentityProvider(
            authorization=request.headers.get(config.header),
            scheme=config.scheme,
            jwt_provider=jwt_provider,
            user_repository=user_repository,
        )
