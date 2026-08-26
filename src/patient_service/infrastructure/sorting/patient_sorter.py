import asyncio
from collections.abc import Callable, Mapping
from concurrent.futures import Executor, ProcessPoolExecutor
from functools import partial
from types import MappingProxyType
from typing import Any, ClassVar, override

from parallel_sort import MergeRound, SortBackend, SortResult, merge_sort
from patient_service.application.dto.sorting import (
    MergeRoundView,
    PatientSortField,
    SortOrder,
    SortStats,
)
from patient_service.application.interfaces.patient_sorter import (
    IPatientSorter,
    SortedPatients,
)
from patient_service.domain.entities.patient import Patient
from patient_service.domain.errors.base import ValidationError


class SortProcessPool(ProcessPoolExecutor):
    pass


class ParallelPatientSorter(IPatientSorter):
    # Keys must survive a trip through a process, so every one of these yields a plain
    # comparable value — never the patient itself.
    _SORT_KEYS: ClassVar[Mapping[PatientSortField, Callable[[Patient], Any]]] = MappingProxyType(
        {
            PatientSortField.LAST_NAME: lambda patient: patient.full_name.last_name,
            PatientSortField.ADMISSION_DATE: lambda patient: patient.admission_date,
            PatientSortField.STATUS: lambda patient: patient.status.value,
            PatientSortField.ID: lambda patient: str(patient.id),
        }
    )
    _WORKERS_FIELD: ClassVar[str] = "threads"

    def __init__(
        self,
        pool: SortProcessPool,
        default_backend: SortBackend,
        max_workers: int,
        min_parallel_size: int,
    ) -> None:
        self._pool: SortProcessPool = pool
        self._default_backend: SortBackend = default_backend
        self._max_workers: int = max_workers
        self._min_parallel_size: int = min_parallel_size

    @override
    async def sort(
        self,
        patients: list[Patient],
        *,
        field: PatientSortField,
        order: SortOrder,
        workers: int,
        backend: SortBackend | None = None,
    ) -> SortedPatients:
        self._validate_workers(workers)
        effective_backend: SortBackend = backend or self._default_backend

        # Sorting is CPU work: running it inline would block the event loop and stall
        # every other request for its whole duration.
        loop: asyncio.AbstractEventLoop = asyncio.get_running_loop()
        result: SortResult[Patient] = await loop.run_in_executor(
            None,
            partial(
                merge_sort,
                patients,
                key=self._SORT_KEYS[field],
                reverse=order is SortOrder.DESC,
                workers=workers,
                backend=effective_backend,
                executor=self._executor_for(effective_backend),
                min_parallel_size=self._min_parallel_size,
            ),
        )

        return SortedPatients(
            patients=result.items,
            stats=SortStats(
                field=field,
                order=order,
                workers=result.workers,
                backend=result.backend,
                requested_backend=result.requested_backend,
                elapsed_ms=result.elapsed_ms,
                rounds=[_round_view(round_) for round_ in result.rounds],
            ),
        )

    def _validate_workers(self, workers: int) -> None:
        if not 1 <= workers <= self._max_workers:
            raise ValidationError(
                field=self._WORKERS_FIELD,
                reason=f"must be between 1 and {self._max_workers}",
            )

    def _executor_for(self, backend: SortBackend) -> Executor | None:
        # The process pool lives as long as the app does — building one per request would
        # cost more than the sort. Thread pools are cheap, so the library makes its own.
        return self._pool if backend is SortBackend.PROCESS else None


def _round_view(round_: MergeRound) -> MergeRoundView:
    return MergeRoundView(workers=round_.workers, parts=round_.parts)
