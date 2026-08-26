from dishka import BaseScope, Provider, Scope, provide

from auth_service.application.interactors.get_me import GetMe
from auth_service.application.interactors.login_user import LoginUser
from auth_service.application.interactors.refresh_token import RefreshToken
from auth_service.application.interactors.register_user import RegisterUser
from auth_service.application.interfaces.auth.identity_provider import IIdentityProvider
from auth_service.application.interfaces.auth.jwt_provider import IJWTProvider
from auth_service.application.interfaces.auth.password_hasher import IPasswordHasher
from auth_service.application.interfaces.transaction_manager import (
    AbstractTransactionManager,
)
from auth_service.application.interfaces.user_repository import IUserRepository


class InteractorsProvider(Provider):
    scope: BaseScope | None = Scope.REQUEST

    @provide
    def register_user(
        self,
        user_repository: IUserRepository,
        password_hasher: IPasswordHasher,
        transaction_manager: AbstractTransactionManager,
    ) -> RegisterUser:
        return RegisterUser(user_repository, password_hasher, transaction_manager)

    @provide
    def login_user(
        self,
        user_repository: IUserRepository,
        password_hasher: IPasswordHasher,
        jwt_provider: IJWTProvider,
    ) -> LoginUser:
        return LoginUser(user_repository, password_hasher, jwt_provider)

    @provide
    def refresh_token(
        self,
        user_repository: IUserRepository,
        jwt_provider: IJWTProvider,
    ) -> RefreshToken:
        return RefreshToken(user_repository, jwt_provider)

    @provide
    def get_me(self, identity_provider: IIdentityProvider) -> GetMe:
        return GetMe(identity_provider)
