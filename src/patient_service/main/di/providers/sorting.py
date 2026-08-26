from collections.abc import Iterator
from multiprocessing import get_context

from dishka import BaseScope, Provider, Scope, provide

from parallel_sort import default_start_method
from patient_service.application.interfaces.patient_sorter import IPatientSorter
from patient_service.infrastructure.sorting.patient_sorter import (
    ParallelPatientSorter,
    SortProcessPool,
)
from patient_service.main.config.sorting import SortingConfig


class SortingProvider(Provider):
    scope: BaseScope | None = Scope.APP

    @provide
    def process_pool(self, config: SortingConfig) -> Iterator[SortProcessPool]:
        # Workers are spawned lazily on first submit, so holding the pool for the whole
        # application lifetime costs nothing until something is actually sorted.
        pool = SortProcessPool(
            max_workers=config.max_workers,
            mp_context=get_context(config.mp_start_method or default_start_method()),
        )
        yield pool
        pool.shutdown(wait=False, cancel_futures=True)

    @provide
    def patient_sorter(self, config: SortingConfig, pool: SortProcessPool) -> IPatientSorter:
        return ParallelPatientSorter(
            pool,
            default_backend=config.backend,
            max_workers=config.max_workers,
            min_parallel_size=config.min_parallel_size,
        )
