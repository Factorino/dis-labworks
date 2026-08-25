from collections.abc import Callable, Sequence
from typing import override

from adaptix import P
from adaptix.conversion import get_converter, link
from sqlalchemy import Result, Select, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from report_service.application.dto.enums import PatientStatus
from report_service.application.dto.patient import PatientRecordDTO
from report_service.application.dto.report import (
    PatientsReportResponse,
    PatientsStatusSummaryResponse,
    StatusCount,
)
from report_service.application.interfaces.patient_reader import IPatientReader
from report_service.infrastructure.database.models.patient import PatientORM


_to_dto: Callable[[PatientORM], PatientRecordDTO] = get_converter(
    PatientORM,
    PatientRecordDTO,
    recipe=[
        link(P[PatientORM].status, P[PatientRecordDTO].status, coercer=PatientStatus),
    ],
)


class SAPatientReader(IPatientReader):
    def __init__(self, session: AsyncSession) -> None:
        self._session: AsyncSession = session

    @override
    async def list_patients(self) -> PatientsReportResponse:
        stmt: Select[tuple[PatientORM]] = select(PatientORM).order_by(PatientORM.admission_date)
        result: Result[tuple[PatientORM]] = await self._session.execute(stmt)
        orm_objs: Sequence[PatientORM] = result.scalars().all()
        dto_objs: list[PatientRecordDTO] = [_to_dto(orm_obj) for orm_obj in orm_objs]
        return PatientsReportResponse(patients=dto_objs)

    @override
    async def count_by_status(self) -> PatientsStatusSummaryResponse:
        stmt: Select[tuple[str, int]] = select(
            PatientORM.status,
            func.count().label("count"),
        ).group_by(PatientORM.status)

        result: Result[tuple[str, int]] = await self._session.execute(stmt)
        counts: dict[PatientStatus, int] = {
            PatientStatus(status_value): count for status_value, count in result.all()
        }

        summary: list[StatusCount] = [
            StatusCount(status=status, count=counts.get(status, 0)) for status in PatientStatus
        ]
        return PatientsStatusSummaryResponse(summary=summary)
