from dishka.integrations.fastapi import DishkaRoute, FromDishka
from fastapi import APIRouter, Response, status

from patient_service.application.dto.report import (
    ExportPatientsReportResponse,
    PatientsReportResponse,
    PatientsStatusSummaryResponse,
)
from patient_service.application.dto.storage import ReportFileResponse, ReportFilesResponse
from patient_service.application.interactors.report.export_patients_report import (
    ExportPatientsReport,
)
from patient_service.application.interactors.report.get_report_file import (
    GetReportFile,
    GetReportFileRequest,
)
from patient_service.application.interactors.report.list_patients_report import (
    ListPatientsReport,
)
from patient_service.application.interactors.report.list_report_files import ListReportFiles
from patient_service.application.interactors.report.patients_status_summary import (
    PatientsStatusSummary,
)
from patient_service.presentation.api.dependencies.auth import BearerToken


router = APIRouter(prefix="/reports", tags=["Reports"], route_class=DishkaRoute)


@router.get("/patients")
async def list_patients_report(
    interactor: FromDishka[ListPatientsReport],
    _token: BearerToken,
) -> PatientsReportResponse:
    return await interactor.execute()


@router.get("/patients/summary")
async def patients_status_summary(
    interactor: FromDishka[PatientsStatusSummary],
    _token: BearerToken,
) -> PatientsStatusSummaryResponse:
    return await interactor.execute()


@router.post("/patients/export", status_code=status.HTTP_202_ACCEPTED)
async def export_patients_report(
    interactor: FromDishka[ExportPatientsReport],
    _token: BearerToken,
) -> ExportPatientsReportResponse:
    return await interactor.execute()


@router.get("/files")
async def list_report_files(
    interactor: FromDishka[ListReportFiles],
    _token: BearerToken,
) -> ReportFilesResponse:
    return await interactor.execute()


@router.get("/files/{name}", response_class=Response)
async def download_report_file(
    name: str,
    interactor: FromDishka[GetReportFile],
    _token: BearerToken,
) -> Response:
    report_file: ReportFileResponse = await interactor.execute(GetReportFileRequest(name=name))
    return Response(
        content=report_file.content,
        media_type=report_file.content_type,
        headers={"Content-Disposition": f'attachment; filename="{report_file.name}"'},
    )
