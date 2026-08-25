from collections.abc import Callable, Sequence
from typing import override

from adaptix import P
from adaptix.conversion import get_converter, link
from sqlalchemy import Delete, Result, Select, delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from patient_service.application.interfaces.patient_repository import IPatientRepository
from patient_service.domain.entities.patient import Patient
from patient_service.domain.entities.patient_id import PatientId
from patient_service.domain.enums import PatientStatus
from patient_service.domain.value_objects.diagnosis import Diagnosis
from patient_service.domain.value_objects.full_name import FullName
from patient_service.domain.value_objects.treatment import Treatment
from patient_service.infrastructure.database.common.exception_handler import (
    handle_sqlalchemy_errors,
)
from patient_service.infrastructure.database.models.patient import PatientORM


_to_orm: Callable[[Patient], PatientORM] = get_converter(
    Patient,
    PatientORM,
    recipe=[
        link(P[Patient].full_name, P[PatientORM].full_name, coercer=lambda fn: fn.full),
        link(P[Patient].diagnosis, P[PatientORM].diagnosis, coercer=lambda d: d.value),
        link(
            P[Patient].treatment,
            P[PatientORM].treatment,
            coercer=lambda t: t.value if t is not None else None,
        ),
    ],
)

_to_domain: Callable[[PatientORM], Patient] = get_converter(
    PatientORM,
    Patient,
    recipe=[
        link(P[PatientORM].full_name, P[Patient].full_name, coercer=FullName.from_str),
        link(P[PatientORM].diagnosis, P[Patient].diagnosis, coercer=lambda v: Diagnosis(value=v)),
        link(
            P[PatientORM].treatment,
            P[Patient].treatment,
            coercer=lambda v: Treatment(value=v) if v is not None else None,
        ),
    ],
)


class SAPatientRepository(IPatientRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session: AsyncSession = session

    @override
    @handle_sqlalchemy_errors
    async def find_by_id(self, id: PatientId) -> Patient | None:
        orm_obj: PatientORM | None = await self._session.get(PatientORM, id)
        return _to_domain(orm_obj) if orm_obj is not None else None

    @override
    @handle_sqlalchemy_errors
    async def list(self, status: PatientStatus | None = None) -> list[Patient]:
        stmt: Select[tuple[PatientORM]] = select(PatientORM)
        if status is not None:
            stmt = stmt.where(PatientORM.status == status)

        result: Result[tuple[PatientORM]] = await self._session.execute(stmt)
        orm_objs: Sequence[PatientORM] = result.scalars().all()
        return [_to_domain(orm_obj) for orm_obj in orm_objs]

    @override
    @handle_sqlalchemy_errors
    async def add(self, patient: Patient) -> None:
        self._session.add(_to_orm(patient))

    @override
    @handle_sqlalchemy_errors
    async def update(self, patient: Patient) -> None:
        await self._session.merge(_to_orm(patient))

    @override
    @handle_sqlalchemy_errors
    async def delete(self, patient: Patient) -> None:
        stmt: Delete = delete(PatientORM).where(PatientORM.id == patient.id)
        await self._session.execute(stmt)

    @override
    @handle_sqlalchemy_errors
    async def count_by_status(self, status: PatientStatus) -> int:
        query: Select[tuple[int]] = (
            select(func.count()).select_from(PatientORM).where(PatientORM.status == status)
        )
        result: Result[tuple[int]] = await self._session.execute(query)
        return result.scalar_one()
