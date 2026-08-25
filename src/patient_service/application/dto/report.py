from datetime import datetime

from patient_service.application.dto.base import DTO
from patient_service.application.dto.enums import ContentType
from patient_service.application.types import FileSize
from patient_service.domain.entities.patient_id import PatientId
from patient_service.domain.enums import PatientStatus


class PatientRecordDTO(DTO):
    id: PatientId
    full_name: str
    status: PatientStatus
    diagnosis: str
    treatment: str | None
    admission_date: datetime
    discharge_date: datetime | None


class PatientsReportResponse(DTO):
    patients: list[PatientRecordDTO]


class StatusCount(DTO):
    status: PatientStatus
    count: int


class PatientsStatusSummaryResponse(DTO):
    summary: list[StatusCount]


class StoredFileDTO(DTO):
    name: str
    size: FileSize
    content_type: ContentType
    created_at: datetime


class ExportPatientsReportResponse(DTO):
    file: StoredFileDTO
