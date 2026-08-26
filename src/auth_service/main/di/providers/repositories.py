from dishka import BaseScope, Provider, Scope, provide
from sqlalchemy.ext.asyncio import AsyncSession

from auth_service.application.interfaces.user_repository import IUserRepository
from auth_service.infrastructure.database.repositories.user import SAUserRepository


class RepositoriesProvider(Provider):
    scope: BaseScope | None = Scope.REQUEST

    @provide
    def user_repository(self, session: AsyncSession) -> IUserRepository:
        return SAUserRepository(session)
