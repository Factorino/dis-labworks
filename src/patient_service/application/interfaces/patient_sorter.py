from abc import abstractmethod
from dataclasses import dataclass
from typing import Protocol

from parallel_sort import SortBackend
from patient_service.application.dto.sorting import PatientSortField, SortOrder, SortStats
from patient_service.domain.entities.patient import Patient


@dataclass(frozen=True, slots=True)
class SortedPatients:
    patients: list[Patient]
    stats: SortStats


class IPatientSorter(Protocol):
    @abstractmethod
    async def sort(
        self,
        patients: list[Patient],
        *,
        field: PatientSortField,
        order: SortOrder,
        workers: int,
        backend: SortBackend | None = None,
    ) -> SortedPatients: ...
