from typing import override

from sqlalchemy.ext.asyncio import AsyncSession

from patient_service.application.interfaces.transaction_manager import AbstractTransactionManager
from patient_service.infrastructure.database.common.exception_handler import (
    handle_sqlalchemy_errors,
)


class SATransactionManager(AbstractTransactionManager):
    def __init__(self, session: AsyncSession) -> None:
        self._session: AsyncSession = session

    @override
    @handle_sqlalchemy_errors
    async def commit(self) -> None:
        await self._session.commit()

    @override
    async def rollback(self) -> None:
        await self._session.rollback()
