from typing import TYPE_CHECKING, override

from patient_service.application.dto.base import DTO
from patient_service.application.dto.views.patient import PatientView
from patient_service.application.errors.base import NotFoundError
from patient_service.application.interfaces.auth import IIdentityProvider
from patient_service.application.interfaces.interactor import Interactor
from patient_service.application.interfaces.patient_repository import IPatientRepository
from patient_service.domain.entities.patient_id import PatientId


if TYPE_CHECKING:
    from patient_service.domain.entities.patient import Patient


class GetPatientRequest(DTO):
    patient_id: PatientId


class GetPatientResponse(DTO):
    patient: PatientView


class GetPatient(Interactor[GetPatientRequest, GetPatientResponse]):
    def __init__(
        self,
        identity_provider: IIdentityProvider,
        patient_repository: IPatientRepository,
    ) -> None:
        self._idp: IIdentityProvider = identity_provider
        self._repo: IPatientRepository = patient_repository

    @override
    async def execute(self, request: GetPatientRequest) -> GetPatientResponse:
        await self._idp.get_user()

        patient: Patient | None = await self._repo.find_by_id(request.patient_id)
        if patient is None:
            raise NotFoundError(entity="Patient", uid=request.patient_id)

        return GetPatientResponse(patient=PatientView.from_domain(patient))
