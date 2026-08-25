from dishka import BaseScope, Provider, Scope, provide
from sqlalchemy.ext.asyncio import AsyncSession

from report_service.application.interfaces.patient_reader import IPatientReader
from report_service.infrastructure.database.readers.patient import SAPatientReader


class ReadersProvider(Provider):
    scope: BaseScope | None = Scope.REQUEST

    @provide
    def patient_reader(self, session: AsyncSession) -> IPatientReader:
        return SAPatientReader(session)
