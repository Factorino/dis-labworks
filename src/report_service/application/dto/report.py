from report_service.application.dto.base import DTO
from report_service.application.dto.enums import PatientStatus
from report_service.application.dto.patient import PatientRecordDTO


class PatientsReportResponse(DTO):
    patients: list[PatientRecordDTO]


class StatusCount(DTO):
    status: PatientStatus
    count: int


class PatientsStatusSummaryResponse(DTO):
    summary: list[StatusCount]
