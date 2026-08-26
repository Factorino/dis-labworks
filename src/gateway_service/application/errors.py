from dataclasses import dataclass
from typing import override


@dataclass(slots=True)
class AuthenticationError(Exception):
    @override
    def __str__(self) -> str:
        return "Authentication failed"


@dataclass(slots=True)
class MissingCredentialsError(AuthenticationError):
    scheme: str

    @override
    def __str__(self) -> str:
        return f"Authorization header with a '{self.scheme}' token is required"


@dataclass(slots=True)
class InvalidTokenError(AuthenticationError):
    reason: str = "malformed or signed by an unknown key"

    @override
    def __str__(self) -> str:
        return f"Token is invalid: {self.reason}"


@dataclass(slots=True)
class TokenExpiredError(AuthenticationError):
    @override
    def __str__(self) -> str:
        return "Token has expired"
