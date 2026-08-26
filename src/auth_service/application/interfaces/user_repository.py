from abc import abstractmethod
from typing import Protocol

from auth_service.domain.entities.user import User, UserId
from auth_service.domain.value_objects.username import Username


class IUserRepository(Protocol):
    @abstractmethod
    async def find_by_id(self, id: UserId) -> User | None: ...

    @abstractmethod
    async def find_by_username(self, username: Username) -> User | None: ...

    @abstractmethod
    async def add(self, user: User) -> None: ...
