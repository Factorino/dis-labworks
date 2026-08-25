from enum import StrEnum, auto


class StatusCode(StrEnum):
    INFRASTRUCTURE_ERROR = auto()
    MISSING_TRACE_ID_ERROR = auto()
