from enum import StrEnum


class SortBackend(StrEnum):
    SEQUENTIAL = "sequential"
    THREAD = "thread"
    PROCESS = "process"
