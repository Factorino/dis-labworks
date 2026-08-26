from typing import TYPE_CHECKING, override

from patient_service.application.dto.base import DTO
from patient_service.application.dto.views.patient import PatientView
from patient_service.application.errors.base import NotFoundError
from patient_service.application.interfaces.auth import IIdentityProvider
from patient_service.application.interfaces.interactor import Interactor
from patient_service.application.interfaces.patient_repository import IPatientRepository
from patient_service.application.interfaces.transaction_manager import (
    AbstractTransactionManager,
)
from patient_service.domain.entities.patient_id import PatientId
from patient_service.domain.value_objects.treatment import Treatment


if TYPE_CHECKING:
    from patient_service.domain.entities.patient import Patient


class PrescribeTreatmentBody(DTO):
    treatment: str


class PrescribeTreatmentRequest(PrescribeTreatmentBody):
    patient_id: PatientId


class PrescribeTreatmentResponse(DTO):
    patient: PatientView


class PrescribeTreatment(Interactor[PrescribeTreatmentRequest, PrescribeTreatmentResponse]):
    def __init__(
        self,
        identity_provider: IIdentityProvider,
        patient_repository: IPatientRepository,
        transaction_manager: AbstractTransactionManager,
    ) -> None:
        self._idp: IIdentityProvider = identity_provider
        self._repo: IPatientRepository = patient_repository
        self._txm: AbstractTransactionManager = transaction_manager

    @override
    async def execute(self, request: PrescribeTreatmentRequest) -> PrescribeTreatmentResponse:
        await self._idp.get_user()

        patient: Patient | None = await self._repo.find_by_id(request.patient_id)
        if patient is None:
            raise NotFoundError(entity="Patient", uid=request.patient_id)

        patient.prescribe_treatment(Treatment(value=request.treatment))

        await self._repo.update(patient)
        await self._txm.commit()

        return PrescribeTreatmentResponse(patient=PatientView.from_domain(patient))
