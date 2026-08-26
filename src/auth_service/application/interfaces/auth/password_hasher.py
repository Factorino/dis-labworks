from abc import abstractmethod
from typing import Protocol

from auth_service.domain.types import PasswordHash
from auth_service.domain.value_objects.plain_password import PlainPassword


class IPasswordHasher(Protocol):
    @abstractmethod
    def hash(self, password: PlainPassword) -> PasswordHash: ...

    @abstractmethod
    def verify(self, password: PlainPassword, hashed: PasswordHash) -> bool: ...
