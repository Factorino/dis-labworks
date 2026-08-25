from collections.abc import AsyncIterator

from dishka import BaseScope, Provider, Scope, provide

from gateway_service.infrastructure.clients.http.base import (
    PatientServiceHttpClient,
    ReportServiceHttpClient,
)
from gateway_service.main.config.clients import ClientsConfig


class HttpClientsProvider(Provider):
    scope: BaseScope | None = Scope.APP

    @provide
    async def patient_service_http_client(
        self, config: ClientsConfig
    ) -> AsyncIterator[PatientServiceHttpClient]:
        client = PatientServiceHttpClient(
            base_url=config.patient_service_url, timeout=config.timeout
        )
        yield client
        await client.aclose()

    @provide
    async def report_service_http_client(
        self, config: ClientsConfig
    ) -> AsyncIterator[ReportServiceHttpClient]:
        client = ReportServiceHttpClient(
            base_url=config.report_service_url, timeout=config.timeout
        )
        yield client
        await client.aclose()
