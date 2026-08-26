from datetime import UTC, datetime
from typing import override
from uuid import uuid4

from auth_service.application.dto.base import DTO
from auth_service.application.dto.views.user import UserView
from auth_service.application.errors.base import AlreadyExistsError
from auth_service.application.interfaces.auth.password_hasher import IPasswordHasher
from auth_service.application.interfaces.interactor import Interactor
from auth_service.application.interfaces.transaction_manager import (
    AbstractTransactionManager,
)
from auth_service.application.interfaces.user_repository import IUserRepository
from auth_service.domain.entities.user import User
from auth_service.domain.entities.user_id import UserId
from auth_service.domain.value_objects.plain_password import PlainPassword
from auth_service.domain.value_objects.username import Username


class RegisterUserRequest(DTO):
    username: str
    password: str


class RegisterUserResponse(DTO):
    user: UserView


class RegisterUser(Interactor[RegisterUserRequest, RegisterUserResponse]):
    def __init__(
        self,
        user_repository: IUserRepository,
        password_hasher: IPasswordHasher,
        transaction_manager: AbstractTransactionManager,
    ) -> None:
        self._repo: IUserRepository = user_repository
        self._hasher: IPasswordHasher = password_hasher
        self._txm: AbstractTransactionManager = transaction_manager

    @override
    async def execute(self, request: RegisterUserRequest) -> RegisterUserResponse:
        username = Username(value=request.username)
        password = PlainPassword(value=request.password)

        if await self._repo.find_by_username(username) is not None:
            raise AlreadyExistsError(entity=f"User '{username}'")

        user = User(
            id=UserId(uuid4()),
            username=username,
            password_hash=self._hasher.hash(password),
            created_at=datetime.now(tz=UTC),
        )

        await self._repo.add(user)
        await self._txm.commit()

        return RegisterUserResponse(user=UserView.from_domain(user))
