from enum import StrEnum

from parallel_sort import SortBackend
from patient_service.application.dto.base import DTO


class PatientSortField(StrEnum):
    LAST_NAME = "last_name"
    ADMISSION_DATE = "admission_date"
    STATUS = "status"
    ID = "id"


class SortOrder(StrEnum):
    ASC = "asc"
    DESC = "desc"


class MergeRoundView(DTO):
    workers: int
    parts: int


class SortStats(DTO):
    field: PatientSortField
    order: SortOrder
    workers: int
    # What actually ran: below `min_parallel_size` the parallel backends step aside and
    # this comes back as "sequential" even though `requested_backend` says otherwise.
    backend: SortBackend
    requested_backend: SortBackend
    elapsed_ms: float
    rounds: list[MergeRoundView]
