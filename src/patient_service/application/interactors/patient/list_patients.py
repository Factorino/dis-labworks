from typing import TYPE_CHECKING, override

from patient_service.application.dto.base import DTO
from patient_service.application.dto.views.patient import PatientView
from patient_service.application.interfaces.auth import IIdentityProvider
from patient_service.application.interfaces.interactor import Interactor
from patient_service.application.interfaces.patient_repository import IPatientRepository
from patient_service.domain.enums import PatientStatus


if TYPE_CHECKING:
    from patient_service.domain.entities.patient import Patient


class ListPatientsRequest(DTO):
    status: PatientStatus | None = None


class ListPatientsResponse(DTO):
    patients: list[PatientView]


class ListPatients(Interactor[ListPatientsRequest, ListPatientsResponse]):
    def __init__(
        self,
        identity_provider: IIdentityProvider,
        patient_repository: IPatientRepository,
    ) -> None:
        self._idp: IIdentityProvider = identity_provider
        self._repo: IPatientRepository = patient_repository

    @override
    async def execute(self, request: ListPatientsRequest) -> ListPatientsResponse:
        await self._idp.get_user()

        patients: list[Patient] = await self._repo.list(status=request.status)
        views: list[PatientView] = [PatientView.from_domain(patient) for patient in patients]
        return ListPatientsResponse(patients=views)
