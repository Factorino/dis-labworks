from dishka import BaseScope, Provider, Scope, provide
from fastapi import Request

from patient_service.application.interfaces.auth import IAccessTokenVerifier, IIdentityProvider
from patient_service.infrastructure.auth.identity_provider import HTTPIdentityProvider
from patient_service.infrastructure.auth.jwt_verifier import PyJWTAccessTokenVerifier
from patient_service.main.config.auth import AuthConfig


class AuthProvider(Provider):
    scope: BaseScope | None = Scope.APP

    @provide
    def access_token_verifier(self, config: AuthConfig) -> IAccessTokenVerifier:
        return PyJWTAccessTokenVerifier(
            public_key=config.public_key,
            algorithm=config.algorithm,
        )

    @provide(scope=Scope.REQUEST)
    def identity_provider(
        self,
        request: Request,
        config: AuthConfig,
        verifier: IAccessTokenVerifier,
    ) -> IIdentityProvider:
        return HTTPIdentityProvider(
            authorization=request.headers.get(config.header),
            scheme=config.scheme,
            verifier=verifier,
        )
