from typing import TYPE_CHECKING, override

from patient_service.application.dto.base import DTO
from patient_service.application.errors.base import NotFoundError
from patient_service.application.interfaces.auth import IIdentityProvider
from patient_service.application.interfaces.interactor import Interactor
from patient_service.application.interfaces.patient_repository import IPatientRepository
from patient_service.application.interfaces.transaction_manager import (
    AbstractTransactionManager,
)
from patient_service.domain.entities.patient_id import PatientId


if TYPE_CHECKING:
    from patient_service.domain.entities.patient import Patient


class DeletePatientRequest(DTO):
    patient_id: PatientId


class DeletePatient(Interactor[DeletePatientRequest, None]):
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
    async def execute(self, request: DeletePatientRequest) -> None:
        await self._idp.get_user()

        patient: Patient | None = await self._repo.find_by_id(request.patient_id)
        if patient is None:
            raise NotFoundError(entity="Patient", uid=request.patient_id)

        await self._repo.delete(patient)
        await self._txm.commit()
