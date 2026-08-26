from typing import override

from parallel_sort import SortBackend
from patient_service.application.dto.base import DTO
from patient_service.application.dto.sorting import PatientSortField, SortOrder, SortStats
from patient_service.application.dto.views.patient import PatientView
from patient_service.application.interfaces.auth import IIdentityProvider
from patient_service.application.interfaces.interactor import Interactor
from patient_service.application.interfaces.patient_repository import IPatientRepository
from patient_service.application.interfaces.patient_sorter import (
    IPatientSorter,
    SortedPatients,
)
from patient_service.domain.entities.patient import Patient
from patient_service.domain.enums import PatientStatus


class ListPatientsRequest(DTO):
    status: PatientStatus | None = None
    sort_by: PatientSortField | None = None
    order: SortOrder = SortOrder.ASC
    # The assignment's "первоначальное число потоков": how wide the first wave runs.
    workers: int = 1
    backend: SortBackend | None = None


class ListPatientsResponse(DTO):
    patients: list[PatientView]
    # Absent when the request asked for no ordering.
    sort: SortStats | None = None


class ListPatients(Interactor[ListPatientsRequest, ListPatientsResponse]):
    def __init__(
        self,
        identity_provider: IIdentityProvider,
        patient_repository: IPatientRepository,
        patient_sorter: IPatientSorter,
    ) -> None:
        self._idp: IIdentityProvider = identity_provider
        self._repo: IPatientRepository = patient_repository
        self._sorter: IPatientSorter = patient_sorter

    @override
    async def execute(self, request: ListPatientsRequest) -> ListPatientsResponse:
        await self._idp.get_user()

        patients: list[Patient] = await self._repo.list(status=request.status)

        if request.sort_by is None:
            return ListPatientsResponse(patients=_views(patients))

        sorted_patients: SortedPatients = await self._sorter.sort(
            patients,
            field=request.sort_by,
            order=request.order,
            workers=request.workers,
            backend=request.backend,
        )

        return ListPatientsResponse(
            patients=_views(sorted_patients.patients),
            sort=sorted_patients.stats,
        )


def _views(patients: list[Patient]) -> list[PatientView]:
    return [PatientView.from_domain(patient) for patient in patients]
