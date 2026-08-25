from typing import override

from report_service.application.dto.report import PatientsReportResponse
from report_service.application.interfaces.interactor import Interactor
from report_service.application.interfaces.patient_reader import IPatientReader


class ListPatients(Interactor[None, PatientsReportResponse]):
    def __init__(self, patient_reader: IPatientReader) -> None:
        self._reader: IPatientReader = patient_reader

    @override
    async def execute(self, request: None = None) -> PatientsReportResponse:
        return await self._reader.list_patients()
