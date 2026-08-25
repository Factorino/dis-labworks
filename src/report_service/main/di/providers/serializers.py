from dishka import BaseScope, Provider, Scope, provide

from report_service.application.interfaces.report_serializer import IReportSerializer
from report_service.infrastructure.serializers.csv_report import CsvReportSerializer


class SerializersProvider(Provider):
    scope: BaseScope | None = Scope.APP

    @provide
    def report_serializer(self) -> IReportSerializer:
        return CsvReportSerializer()
