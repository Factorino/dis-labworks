from typing import override

from report_service.application.dto.report import PatientsStatusSummaryResponse
from report_service.application.interfaces.interactor import Interactor
from report_service.application.interfaces.patient_reader import IPatientReader


class PatientsStatusSummary(Interactor[None, PatientsStatusSummaryResponse]):
    def __init__(self, patient_reader: IPatientReader) -> None:
        self._reader: IPatientReader = patient_reader

    @override
    async def execute(self, request: None = None) -> PatientsStatusSummaryResponse:
        return await self._reader.count_by_status()
