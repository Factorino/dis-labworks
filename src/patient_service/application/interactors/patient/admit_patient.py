from datetime import UTC, datetime
from typing import override
from uuid import uuid4

from patient_service.application.dto.base import DTO
from patient_service.application.dto.views.patient import PatientView
from patient_service.application.interfaces.interactor import Interactor
from patient_service.application.interfaces.patient_repository import IPatientRepository
from patient_service.application.interfaces.transaction_manager import (
    AbstractTransactionManager,
)
from patient_service.domain.entities.patient import Patient
from patient_service.domain.entities.patient_id import PatientId
from patient_service.domain.enums import PatientStatus
from patient_service.domain.value_objects.diagnosis import Diagnosis
from patient_service.domain.value_objects.full_name import FullName


class AdmitPatientRequest(DTO):
    last_name: str
    first_name: str
    middle_name: str | None = None
    diagnosis: str


class AdmitPatientResponse(DTO):
    patient: PatientView


class AdmitPatient(Interactor[AdmitPatientRequest, AdmitPatientResponse]):
    def __init__(
        self,
        patient_repository: IPatientRepository,
        transaction_manager: AbstractTransactionManager,
    ) -> None:
        self._repo: IPatientRepository = patient_repository
        self._txm: AbstractTransactionManager = transaction_manager

    @override
    async def execute(self, request: AdmitPatientRequest) -> AdmitPatientResponse:
        patient = Patient(
            id=PatientId(uuid4()),
            full_name=FullName(
                last_name=request.last_name,
                first_name=request.first_name,
                middle_name=request.middle_name,
            ),
            status=PatientStatus.ADMITTED,
            diagnosis=Diagnosis(value=request.diagnosis),
            admission_date=datetime.now(tz=UTC),
        )

        await self._repo.add(patient)
        await self._txm.commit()

        return AdmitPatientResponse(patient=PatientView.from_domain(patient))
