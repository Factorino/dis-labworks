from datetime import UTC, datetime, timedelta
from typing import Any, override

import jwt
from pydantic import ValidationError as PydanticValidationError

from auth_service.application.errors.auth import InvalidTokenError, TokenExpiredError
from auth_service.application.errors.base import InternalError
from auth_service.application.interfaces.auth.jwt_provider import (
    IJWTProvider,
    Token,
    TokenData,
    TokenPayload,
    TokenType,
)


class PyJWTProvider(IJWTProvider):
    def __init__(
        self,
        private_key: str,
        public_key: str,
        algorithm: str,
        access_ttl_minutes: int,
        refresh_ttl_minutes: int,
    ) -> None:
        self._private_key: str = private_key
        self._public_key: str = public_key
        self._algorithm: str = algorithm
        self._ttl_minutes: dict[TokenType, int] = {
            TokenType.ACCESS: access_ttl_minutes,
            TokenType.REFRESH: refresh_ttl_minutes,
        }

    @override
    def issue_access_token(self, payload: TokenPayload) -> Token:
        return self._issue_token(payload, TokenType.ACCESS)

    @override
    def issue_refresh_token(self, payload: TokenPayload) -> Token:
        return self._issue_token(payload, TokenType.REFRESH)

    @override
    def decode_token(self, token: Token) -> TokenData:
        try:
            claims: dict[str, Any] = jwt.decode(
                token,
                key=self._public_key,
                algorithms=[self._algorithm],
            )
        except jwt.ExpiredSignatureError as e:
            raise TokenExpiredError from e
        except jwt.InvalidTokenError as e:
            raise InvalidTokenError from e

        try:
            return TokenData.model_validate(claims)
        except PydanticValidationError as e:
            raise InvalidTokenError from e

    def _issue_token(self, payload: TokenPayload, token_type: TokenType) -> Token:
        issued_at: datetime = datetime.now(tz=UTC)
        expires_at: datetime = issued_at + timedelta(minutes=self._ttl_minutes[token_type])

        token_data = TokenData(
            sub=payload.sub,
            username=payload.username,
            type=token_type,
            iat=int(issued_at.timestamp()),
            exp=int(expires_at.timestamp()),
        )

        try:
            return Token(
                jwt.encode(
                    token_data.model_dump(mode="json"),
                    key=self._private_key,
                    algorithm=self._algorithm,
                )
            )
        except jwt.PyJWTError as e:
            raise InternalError from e
