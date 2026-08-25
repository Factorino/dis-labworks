from dishka.integrations.fastapi import DishkaRoute, FromDishka
from fastapi import APIRouter, status

from report_service.application.dto.report import (
    PatientsReportResponse,
    PatientsStatusSummaryResponse,
)
from report_service.application.interactors.export_patients_report import (
    ExportPatientsReport,
    ExportPatientsReportResponse,
)
from report_service.application.interactors.list_patients import ListPatients
from report_service.application.interactors.patients_status_summary import PatientsStatusSummary


router = APIRouter(prefix="/reports", tags=["Reports"], route_class=DishkaRoute)


@router.get("/patients")
async def list_patients(interactor: FromDishka[ListPatients]) -> PatientsReportResponse:
    return await interactor.execute()


@router.get("/patients/summary")
async def patients_status_summary(
    interactor: FromDishka[PatientsStatusSummary],
) -> PatientsStatusSummaryResponse:
    return await interactor.execute()


@router.post("/patients/export", status_code=status.HTTP_202_ACCEPTED)
async def export_patients_report(
    interactor: FromDishka[ExportPatientsReport],
) -> ExportPatientsReportResponse:
    return await interactor.execute()
