from typing import Annotated

from dishka.integrations.fastapi import DishkaRoute, FromDishka
from fastapi import APIRouter, Query, status

from parallel_sort import SortBackend
from patient_service.application.dto.sorting import PatientSortField, SortOrder
from patient_service.application.interactors.patient.admit_patient import (
    AdmitPatient,
    AdmitPatientRequest,
    AdmitPatientResponse,
)
from patient_service.application.interactors.patient.delete_patient import (
    DeletePatient,
    DeletePatientRequest,
)
from patient_service.application.interactors.patient.discharge_patient import (
    DischargePatient,
    DischargePatientRequest,
    DischargePatientResponse,
)
from patient_service.application.interactors.patient.get_patient import (
    GetPatient,
    GetPatientRequest,
    GetPatientResponse,
)
from patient_service.application.interactors.patient.list_patients import (
    ListPatients,
    ListPatientsRequest,
    ListPatientsResponse,
)
from patient_service.application.interactors.patient.prescribe_treatment import (
    PrescribeTreatment,
    PrescribeTreatmentBody,
    PrescribeTreatmentRequest,
    PrescribeTreatmentResponse,
)
from patient_service.domain.entities.patient_id import PatientId
from patient_service.domain.enums import PatientStatus
from patient_service.presentation.api.dependencies.auth import BearerToken


router = APIRouter(prefix="/patients", tags=["Patients"], route_class=DishkaRoute)


@router.post("", status_code=status.HTTP_201_CREATED)
async def admit_patient(
    request: AdmitPatientRequest,
    interactor: FromDishka[AdmitPatient],
    _token: BearerToken,
) -> AdmitPatientResponse:
    return await interactor.execute(request)


@router.get("")
async def list_patients(
    interactor: FromDishka[ListPatients],
    _token: BearerToken,
    *,
    patient_status: Annotated[PatientStatus | None, Query(alias="status")] = None,
    sort_by: Annotated[
        PatientSortField | None,
        Query(description="Sort the result with the parallel merge sort library"),
    ] = None,
    order: Annotated[SortOrder, Query()] = SortOrder.ASC,
    threads: Annotated[int, Query(ge=1, description="Initial number of parallel workers")] = 1,
    backend: Annotated[
        SortBackend | None, Query(description="Defaults to the service configuration")
    ] = None,
) -> ListPatientsResponse:
    request = ListPatientsRequest(
        status=patient_status,
        sort_by=sort_by,
        order=order,
        workers=threads,
        backend=backend,
    )
    return await interactor.execute(request)


@router.get("/{patient_id}")
async def get_patient(
    patient_id: PatientId,
    interactor: FromDishka[GetPatient],
    _token: BearerToken,
) -> GetPatientResponse:
    request = GetPatientRequest(patient_id=patient_id)
    return await interactor.execute(request)


@router.patch("/{patient_id}/treatment")
async def prescribe_treatment(
    patient_id: PatientId,
    body: PrescribeTreatmentBody,
    interactor: FromDishka[PrescribeTreatment],
    _token: BearerToken,
) -> PrescribeTreatmentResponse:
    request = PrescribeTreatmentRequest(patient_id=patient_id, treatment=body.treatment)
    return await interactor.execute(request)


@router.patch("/{patient_id}/discharge")
async def discharge_patient(
    patient_id: PatientId,
    interactor: FromDishka[DischargePatient],
    _token: BearerToken,
) -> DischargePatientResponse:
    request = DischargePatientRequest(patient_id=patient_id)
    return await interactor.execute(request)


@router.delete("/{patient_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_patient(
    patient_id: PatientId,
    interactor: FromDishka[DeletePatient],
    _token: BearerToken,
) -> None:
    request = DeletePatientRequest(patient_id=patient_id)
    await interactor.execute(request)
