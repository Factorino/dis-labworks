from dataclasses import dataclass
from typing import override


@dataclass(slots=True)
class ParallelSortError(Exception):
    @override
    def __str__(self) -> str:
        return "Parallel sort failed"


@dataclass(slots=True)
class InvalidWorkerCountError(ParallelSortError, ValueError):
    workers: int

    @override
    def __str__(self) -> str:
        return f"Worker count must be a positive integer, got {self.workers}"
