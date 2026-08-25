import csv
import io
from typing import ClassVar, override

from report_service.application.dto.enums import ContentType
from report_service.application.dto.patient import PatientRecordDTO
from report_service.application.dto.report import PatientsReportResponse
from report_service.application.interfaces.report_serializer import IReportSerializer
from report_service.application.types import FileContent


class CsvReportSerializer(IReportSerializer):
    _HEADERS: ClassVar[tuple[str, ...]] = (
        "id",
        "full_name",
        "status",
        "diagnosis",
        "treatment",
        "admission_date",
        "discharge_date",
    )
    _FILE_EXTENSION: ClassVar[str] = "csv"
    # BOM-prefixed UTF-8 keeps Cyrillic readable when the report is opened in Excel.
    _ENCODING: ClassVar[str] = "utf-8-sig"
    _LINE_TERMINATOR: ClassVar[str] = "\n"

    @property
    @override
    def content_type(self) -> ContentType:
        return ContentType.CSV

    @property
    @override
    def file_extension(self) -> str:
        return self._FILE_EXTENSION

    @override
    def serialize(self, report: PatientsReportResponse) -> FileContent:
        buffer = io.StringIO(newline="")
        writer = csv.DictWriter(
            buffer, fieldnames=self._HEADERS, lineterminator=self._LINE_TERMINATOR
        )

        writer.writeheader()
        for patient in report.patients:
            writer.writerow(self._to_row(patient))

        return FileContent(buffer.getvalue().encode(self._ENCODING))

    def _to_row(self, patient: PatientRecordDTO) -> dict[str, str]:
        return {
            "id": str(patient.id),
            "full_name": patient.full_name,
            "status": patient.status.value,
            "diagnosis": patient.diagnosis,
            "treatment": patient.treatment if patient.treatment is not None else "",
            "admission_date": patient.admission_date.isoformat(),
            "discharge_date": (
                patient.discharge_date.isoformat() if patient.discharge_date is not None else ""
            ),
        }
