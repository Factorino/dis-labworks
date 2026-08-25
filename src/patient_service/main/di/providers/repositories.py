from dishka import BaseScope, Provider, Scope, provide
from sqlalchemy.ext.asyncio import AsyncSession

from patient_service.application.interfaces.patient_repository import IPatientRepository
from patient_service.infrastructure.database.repositories.patient import SAPatientRepository


class RepositoriesProvider(Provider):
    scope: BaseScope | None = Scope.REQUEST

    @provide
    def patient_repository(self, session: AsyncSession) -> IPatientRepository:
        return SAPatientRepository(session)
