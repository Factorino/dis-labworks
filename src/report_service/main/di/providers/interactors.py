from dishka import BaseScope, Provider, Scope, provide

from report_service.application.interactors.export_patients_report import ExportPatientsReport
from report_service.application.interactors.list_patients import ListPatients
from report_service.application.interactors.patients_status_summary import PatientsStatusSummary
from report_service.application.interfaces.patient_reader import IPatientReader
from report_service.application.interfaces.report_publisher import IReportPublisher
from report_service.application.interfaces.report_serializer import IReportSerializer


class InteractorsProvider(Provider):
    scope: BaseScope | None = Scope.REQUEST

    @provide
    def list_patients(self, patient_reader: IPatientReader) -> ListPatients:
        return ListPatients(patient_reader)

    @provide
    def patients_status_summary(self, patient_reader: IPatientReader) -> PatientsStatusSummary:
        return PatientsStatusSummary(patient_reader)

    @provide
    def export_patients_report(
        self,
        patient_reader: IPatientReader,
        report_serializer: IReportSerializer,
        report_publisher: IReportPublisher,
    ) -> ExportPatientsReport:
        return ExportPatientsReport(patient_reader, report_serializer, report_publisher)
