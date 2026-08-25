from dataclasses import field
from typing import ClassVar

from patient_service.domain.entities.patient_id import PatientId
from patient_service.domain.errors.base import DomainError, error
from patient_service.domain.errors.status_code import StatusCode


@error
class PatientAlreadyDischargedError(DomainError):
    code: ClassVar[str] = StatusCode.DOMAIN_ERROR
    msg: str = "A patient with id={uid} is already discharged"

    uid: PatientId = field(kw_only=True)
