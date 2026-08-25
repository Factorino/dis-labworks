from datetime import datetime
from typing import Self

from patient_service.application.dto.base import DTO
from patient_service.domain.entities.patient import Patient
from patient_service.domain.entities.patient_id import PatientId
from patient_service.domain.enums import PatientStatus


class PatientView(DTO):
    id: PatientId
    last_name: str
    first_name: str
    middle_name: str | None
    status: PatientStatus
    diagnosis: str
    treatment: str | None
    admission_date: datetime
    discharge_date: datetime | None

    @classmethod
    def from_domain(cls, patient: Patient) -> Self:
        return cls(
            id=patient.id,
            last_name=patient.full_name.last_name,
            first_name=patient.full_name.first_name,
            middle_name=patient.full_name.middle_name,
            status=patient.status,
            diagnosis=str(patient.diagnosis),
            treatment=str(patient.treatment) if patient.treatment is not None else None,
            admission_date=patient.admission_date,
            discharge_date=patient.discharge_date,
        )
