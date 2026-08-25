from datetime import datetime
from uuid import UUID

from report_service.application.dto.base import DTO
from report_service.application.dto.enums import PatientStatus


class PatientRecordDTO(DTO):
    id: UUID
    full_name: str
    status: PatientStatus
    diagnosis: str
    treatment: str | None
    admission_date: datetime
    discharge_date: datetime | None
