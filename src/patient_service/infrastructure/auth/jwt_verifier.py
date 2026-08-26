from typing import Any, ClassVar, override
from uuid import UUID

import jwt

from patient_service.application.errors.auth import InvalidTokenError, TokenExpiredError
from patient_service.application.interfaces.auth import (
    AuthenticatedUser,
    IAccessTokenVerifier,
)


class PyJWTAccessTokenVerifier(IAccessTokenVerifier):
    # Only auth-service can mint tokens (it alone holds the private key); every other
    # service verifies them locally with the public one, so no call leaves the process.
    _ACCESS_TOKEN_TYPE: ClassVar[str] = "access"  # noqa: S105

    def __init__(self, public_key: str, algorithm: str) -> None:
        self._public_key: str = public_key
        self._algorithm: str = algorithm

    @override
    def verify(self, token: str) -> AuthenticatedUser:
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

        if claims.get("type") != self._ACCESS_TOKEN_TYPE:
            raise InvalidTokenError(reason=f"expected token type '{self._ACCESS_TOKEN_TYPE}'")

        try:
            return AuthenticatedUser(id=UUID(claims["sub"]), username=str(claims["username"]))
        except (KeyError, TypeError, ValueError) as e:
            raise InvalidTokenError(reason="required claims are missing") from e
