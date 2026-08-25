from enum import StrEnum, auto


class StatusCode(StrEnum):
    APP_ERROR = auto()

    APPLICATION_ERROR = auto()
    INTERNAL_ERROR = auto()
    UNEXPECTED_ERROR = auto()
    REPORT_PUBLISH_ERROR = auto()
