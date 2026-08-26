from parallel_sort.backends import SortBackend
from parallel_sort.errors import InvalidWorkerCountError, ParallelSortError
from parallel_sort.parallel import (
    DEFAULT_MIN_PARALLEL_SIZE,
    default_start_method,
    merge_sort,
)
from parallel_sort.result import MergeRound, SortResult


__all__: list[str] = [
    "DEFAULT_MIN_PARALLEL_SIZE",
    "InvalidWorkerCountError",
    "MergeRound",
    "ParallelSortError",
    "SortBackend",
    "SortResult",
    "default_start_method",
    "merge_sort",
]
