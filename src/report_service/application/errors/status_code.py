from enum import StrEnum, auto


class StatusCode(StrEnum):
    APP_ERROR = auto()

    APPLICATION_ERROR = auto()
    INTERNAL_ERROR = auto()
    UNEXPECTED_ERROR = auto()
    UPSTREAM_SERVICE_ERROR = auto()
