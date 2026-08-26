from pydantic import Field

from parallel_sort import DEFAULT_MIN_PARALLEL_SIZE, SortBackend
from patient_service.main.config.base import BaseConfig


class SortingConfig(BaseConfig):
    # Default when the request does not pick one.
    backend: SortBackend = SortBackend.PROCESS
    workers: int = Field(default=4, ge=1)
    # Upper bound for the `threads` query parameter — an unbounded one would let a single
    # request ask for thousands of processes.
    max_workers: int = Field(default=32, ge=1)
    # Below this many patients the parallel backends cost more than they save.
    min_parallel_size: int = Field(default=DEFAULT_MIN_PARALLEL_SIZE, ge=0)
    # None lets the library pick: forkserver where available, otherwise spawn. Never fork —
    # the pool is built inside a service that already holds an event loop and connections.
    mp_start_method: str | None = None
