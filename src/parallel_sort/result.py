from dataclasses import dataclass

from parallel_sort.backends import SortBackend


# One wave of parallel work: `workers` tasks leaving `parts` sorted runs behind.
@dataclass(frozen=True, slots=True)
class MergeRound:
    workers: int
    parts: int


@dataclass(frozen=True, slots=True)
class SortResult[T]:
    items: list[T]
    elapsed_ms: float
    workers: int
    backend: SortBackend
    requested_backend: SortBackend
    rounds: tuple[MergeRound, ...]

    @property
    def fell_back(self) -> bool:
        return self.backend is not self.requested_backend
