from dishka.integrations.fastapi import DishkaRoute, FromDishka
from fastapi import APIRouter

from patient_service.application.dto.report import (
    PatientsReportResponse,
    PatientsStatusSummaryResponse,
)
from patient_service.application.interactors.report.list_patients_report import (
    ListPatientsReport,
)
from patient_service.application.interactors.report.patients_status_summary import (
    PatientsStatusSummary,
)


router = APIRouter(prefix="/reports", tags=["Reports"], route_class=DishkaRoute)


@router.get("/patients")
async def list_patients_report(
    interactor: FromDishka[ListPatientsReport],
) -> PatientsReportResponse:
    return await interactor.execute()


@router.get("/patients/summary")
async def patients_status_summary(
    interactor: FromDishka[PatientsStatusSummary],
) -> PatientsStatusSummaryResponse:
    return await interactor.execute()
