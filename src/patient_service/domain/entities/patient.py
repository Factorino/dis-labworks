from datetime import UTC, datetime

from patient_service.domain.entities.base import Entity, entity
from patient_service.domain.entities.patient_id import PatientId
from patient_service.domain.enums import PatientStatus
from patient_service.domain.errors.patient import PatientAlreadyDischargedError
from patient_service.domain.value_objects.diagnosis import Diagnosis
from patient_service.domain.value_objects.full_name import FullName
from patient_service.domain.value_objects.treatment import Treatment


__all__: list[str] = ["Patient", "PatientId"]


@entity
class Patient(Entity[PatientId]):
    full_name: FullName
    status: PatientStatus
    diagnosis: Diagnosis
    treatment: Treatment | None = None
    admission_date: datetime
    discharge_date: datetime | None = None

    def prescribe_treatment(self, treatment: Treatment) -> None:
        if self.status == PatientStatus.DISCHARGED:
            raise PatientAlreadyDischargedError(uid=self.id)

        self.treatment = treatment

    def discharge(self) -> None:
        if self.status == PatientStatus.DISCHARGED:
            raise PatientAlreadyDischargedError(uid=self.id)

        self.status = PatientStatus.DISCHARGED
        self.discharge_date = datetime.now(tz=UTC)
