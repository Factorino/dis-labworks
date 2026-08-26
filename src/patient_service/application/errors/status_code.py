from enum import StrEnum, auto


class StatusCode(StrEnum):
    APPLICATION_ERROR = auto()
    INTERNAL_ERROR = auto()
    UNEXPECTED_ERROR = auto()
    NOT_FOUND_ERROR = auto()
    ALREADY_EXISTS_ERROR = auto()
    UPSTREAM_SERVICE_ERROR = auto()

    AUTHENTICATION_ERROR = auto()
    MISSING_CREDENTIALS_ERROR = auto()
    INVALID_TOKEN_ERROR = auto()
    TOKEN_EXPIRED_ERROR = auto()
