from collections.abc import Callable
from typing import override

from adaptix import P
from adaptix.conversion import get_converter, link
from sqlalchemy import Result, Select, select
from sqlalchemy.ext.asyncio import AsyncSession

from auth_service.application.interfaces.user_repository import IUserRepository
from auth_service.domain.entities.user import User
from auth_service.domain.entities.user_id import UserId
from auth_service.domain.value_objects.username import Username
from auth_service.infrastructure.database.common.exception_handler import (
    handle_sqlalchemy_errors,
)
from auth_service.infrastructure.database.models.user import UserORM


_to_orm: Callable[[User], UserORM] = get_converter(
    User,
    UserORM,
    recipe=[
        link(P[User].username, P[UserORM].username, coercer=lambda u: u.value),
    ],
)

_to_domain: Callable[[UserORM], User] = get_converter(
    UserORM,
    User,
    recipe=[
        link(P[UserORM].username, P[User].username, coercer=lambda v: Username(value=v)),
    ],
)


class SAUserRepository(IUserRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session: AsyncSession = session

    @override
    @handle_sqlalchemy_errors
    async def find_by_id(self, id: UserId) -> User | None:
        orm_obj: UserORM | None = await self._session.get(UserORM, id)
        return _to_domain(orm_obj) if orm_obj is not None else None

    @override
    @handle_sqlalchemy_errors
    async def find_by_username(self, username: Username) -> User | None:
        stmt: Select[tuple[UserORM]] = select(UserORM).where(UserORM.username == username.value)
        result: Result[tuple[UserORM]] = await self._session.execute(stmt)
        orm_obj: UserORM | None = result.scalar_one_or_none()
        return _to_domain(orm_obj) if orm_obj is not None else None

    @override
    @handle_sqlalchemy_errors
    async def add(self, user: User) -> None:
        self._session.add(_to_orm(user))
