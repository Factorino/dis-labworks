from abc import abstractmethod
from dataclasses import dataclass
from typing import Protocol
from uuid import UUID


@dataclass(frozen=True, slots=True)
class AuthenticatedUser:
    id: UUID
    username: str


class IAccessTokenVerifier(Protocol):
    @abstractmethod
    def verify(self, token: str) -> AuthenticatedUser: ...


class IIdentityProvider(Protocol):
    @abstractmethod
    async def get_user(self) -> AuthenticatedUser: ...
