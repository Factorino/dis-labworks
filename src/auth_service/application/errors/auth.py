from dataclasses import field
from typing import ClassVar

from auth_service.application.errors.base import ApplicationError
from auth_service.application.errors.status_code import StatusCode
from auth_service.domain.errors.base import error


@error
class AuthenticationError(ApplicationError):
    code: ClassVar[str] = StatusCode.AUTHENTICATION_ERROR
    msg: str = "Authentication failed"


@error
class MissingCredentialsError(AuthenticationError):
    code: ClassVar[str] = StatusCode.MISSING_CREDENTIALS_ERROR
    msg: str = "Authorization header with a '{scheme}' token is required"

    scheme: str = field(kw_only=True)


@error
class InvalidCredentialsError(AuthenticationError):
    code: ClassVar[str] = StatusCode.INVALID_CREDENTIALS_ERROR
    msg: str = "Invalid username or password"


@error
class InvalidTokenError(AuthenticationError):
    code: ClassVar[str] = StatusCode.INVALID_TOKEN_ERROR
    msg: str = "Token is invalid: {reason}"

    reason: str = field(default="malformed or signed by an unknown key", kw_only=True)


@error
class TokenExpiredError(AuthenticationError):
    code: ClassVar[str] = StatusCode.TOKEN_EXPIRED_ERROR
    msg: str = "Token has expired"


@error
class UnknownUserError(AuthenticationError):
    code: ClassVar[str] = StatusCode.UNKNOWN_USER_ERROR
    msg: str = "Authenticated user no longer exists"
