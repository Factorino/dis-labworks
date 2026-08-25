from dishka import BaseScope, Provider, Scope, provide

from patient_service.application.interactors.patient.admit_patient import AdmitPatient
from patient_service.application.interactors.patient.delete_patient import DeletePatient
from patient_service.application.interactors.patient.discharge_patient import DischargePatient
from patient_service.application.interactors.patient.get_patient import GetPatient
from patient_service.application.interactors.patient.list_patients import ListPatients
from patient_service.application.interactors.patient.prescribe_treatment import PrescribeTreatment
from patient_service.application.interactors.report.export_patients_report import (
    ExportPatientsReport,
)
from patient_service.application.interactors.report.list_patients_report import (
    ListPatientsReport,
)
from patient_service.application.interactors.report.patients_status_summary import (
    PatientsStatusSummary,
)
from patient_service.application.interfaces.patient_repository import IPatientRepository
from patient_service.application.interfaces.report_client import IReportClient
from patient_service.application.interfaces.transaction_manager import (
    AbstractTransactionManager,
)


class InteractorsProvider(Provider):
    scope: BaseScope | None = Scope.REQUEST

    @provide
    def admit_patient(
        self,
        patient_repository: IPatientRepository,
        transaction_manager: AbstractTransactionManager,
    ) -> AdmitPatient:
        return AdmitPatient(patient_repository, transaction_manager)

    @provide
    def get_patient(self, patient_repository: IPatientRepository) -> GetPatient:
        return GetPatient(patient_repository)

    @provide
    def list_patients(self, patient_repository: IPatientRepository) -> ListPatients:
        return ListPatients(patient_repository)

    @provide
    def prescribe_treatment(
        self,
        patient_repository: IPatientRepository,
        transaction_manager: AbstractTransactionManager,
    ) -> PrescribeTreatment:
        return PrescribeTreatment(patient_repository, transaction_manager)

    @provide
    def discharge_patient(
        self,
        patient_repository: IPatientRepository,
        transaction_manager: AbstractTransactionManager,
    ) -> DischargePatient:
        return DischargePatient(patient_repository, transaction_manager)

    @provide
    def delete_patient(
        self,
        patient_repository: IPatientRepository,
        transaction_manager: AbstractTransactionManager,
    ) -> DeletePatient:
        return DeletePatient(patient_repository, transaction_manager)

    @provide
    def list_patients_report(self, report_client: IReportClient) -> ListPatientsReport:
        return ListPatientsReport(report_client)

    @provide
    def patients_status_summary(self, report_client: IReportClient) -> PatientsStatusSummary:
        return PatientsStatusSummary(report_client)

    @provide
    def export_patients_report(self, report_client: IReportClient) -> ExportPatientsReport:
        return ExportPatientsReport(report_client)
