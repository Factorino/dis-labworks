from abc import abstractmethod
from enum import StrEnum
from typing import NewType, Protocol

from auth_service.application.dto.base import DTO
from auth_service.domain.entities.user_id import UserId


Token = NewType("Token", str)


class TokenType(StrEnum):
    ACCESS = "access"
    REFRESH = "refresh"


class TokenPayload(DTO):
    sub: UserId
    username: str


class TokenData(TokenPayload):
    type: TokenType
    iat: int
    exp: int


class IJWTProvider(Protocol):
    @abstractmethod
    def issue_access_token(self, payload: TokenPayload) -> Token: ...

    @abstractmethod
    def issue_refresh_token(self, payload: TokenPayload) -> Token: ...

    @abstractmethod
    def decode_token(self, token: Token) -> TokenData: ...
