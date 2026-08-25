from enum import StrEnum, auto


class StatusCode(StrEnum):
    APPLICATION_ERROR = auto()
    INTERNAL_ERROR = auto()
    UNEXPECTED_ERROR = auto()
    NOT_FOUND_ERROR = auto()
    ALREADY_EXISTS_ERROR = auto()
    FILE_TOO_LARGE_ERROR = auto()
    STORAGE_ERROR = auto()
