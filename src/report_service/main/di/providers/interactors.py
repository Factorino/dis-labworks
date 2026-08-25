from dishka import BaseScope, Provider, Scope, provide

from report_service.application.interactors.list_patients import ListPatients
from report_service.application.interactors.patients_status_summary import PatientsStatusSummary
from report_service.application.interfaces.patient_reader import IPatientReader


class InteractorsProvider(Provider):
    scope: BaseScope | None = Scope.REQUEST

    @provide
    def list_patients(self, patient_reader: IPatientReader) -> ListPatients:
        return ListPatients(patient_reader)

    @provide
    def patients_status_summary(self, patient_reader: IPatientReader) -> PatientsStatusSummary:
        return PatientsStatusSummary(patient_reader)
