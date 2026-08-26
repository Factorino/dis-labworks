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
from patient_service.application.interactors.report.get_report_file import GetReportFile
from patient_service.application.interactors.report.list_patients_report import (
    ListPatientsReport,
)
from patient_service.application.interactors.report.list_report_files import ListReportFiles
from patient_service.application.interactors.report.patients_status_summary import (
    PatientsStatusSummary,
)
from patient_service.application.interfaces.auth import IIdentityProvider
from patient_service.application.interfaces.patient_repository import IPatientRepository
from patient_service.application.interfaces.patient_sorter import IPatientSorter
from patient_service.application.interfaces.report_client import IReportClient
from patient_service.application.interfaces.storage_client import IStorageClient
from patient_service.application.interfaces.transaction_manager import (
    AbstractTransactionManager,
)


class InteractorsProvider(Provider):
    scope: BaseScope | None = Scope.REQUEST

    @provide
    def admit_patient(
        self,
        identity_provider: IIdentityProvider,
        patient_repository: IPatientRepository,
        transaction_manager: AbstractTransactionManager,
    ) -> AdmitPatient:
        return AdmitPatient(identity_provider, patient_repository, transaction_manager)

    @provide
    def get_patient(
        self,
        identity_provider: IIdentityProvider,
        patient_repository: IPatientRepository,
    ) -> GetPatient:
        return GetPatient(identity_provider, patient_repository)

    @provide
    def list_patients(
        self,
        identity_provider: IIdentityProvider,
        patient_repository: IPatientRepository,
        patient_sorter: IPatientSorter,
    ) -> ListPatients:
        return ListPatients(identity_provider, patient_repository, patient_sorter)

    @provide
    def prescribe_treatment(
        self,
        identity_provider: IIdentityProvider,
        patient_repository: IPatientRepository,
        transaction_manager: AbstractTransactionManager,
    ) -> PrescribeTreatment:
        return PrescribeTreatment(identity_provider, patient_repository, transaction_manager)

    @provide
    def discharge_patient(
        self,
        identity_provider: IIdentityProvider,
        patient_repository: IPatientRepository,
        transaction_manager: AbstractTransactionManager,
    ) -> DischargePatient:
        return DischargePatient(identity_provider, patient_repository, transaction_manager)

    @provide
    def delete_patient(
        self,
        identity_provider: IIdentityProvider,
        patient_repository: IPatientRepository,
        transaction_manager: AbstractTransactionManager,
    ) -> DeletePatient:
        return DeletePatient(identity_provider, patient_repository, transaction_manager)

    @provide
    def list_patients_report(
        self,
        identity_provider: IIdentityProvider,
        report_client: IReportClient,
    ) -> ListPatientsReport:
        return ListPatientsReport(identity_provider, report_client)

    @provide
    def patients_status_summary(
        self,
        identity_provider: IIdentityProvider,
        report_client: IReportClient,
    ) -> PatientsStatusSummary:
        return PatientsStatusSummary(identity_provider, report_client)

    @provide
    def export_patients_report(
        self,
        identity_provider: IIdentityProvider,
        report_client: IReportClient,
    ) -> ExportPatientsReport:
        return ExportPatientsReport(identity_provider, report_client)

    @provide
    def list_report_files(
        self,
        identity_provider: IIdentityProvider,
        storage_client: IStorageClient,
    ) -> ListReportFiles:
        return ListReportFiles(identity_provider, storage_client)

    @provide
    def get_report_file(
        self,
        identity_provider: IIdentityProvider,
        storage_client: IStorageClient,
    ) -> GetReportFile:
        return GetReportFile(identity_provider, storage_client)
