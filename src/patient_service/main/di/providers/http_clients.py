from collections.abc import AsyncIterator

from dishka import BaseScope, Provider, Scope, provide

from patient_service.infrastructure.clients.http.base import (
    ReportServiceHttpClient,
    StorageServiceHttpClient,
)
from patient_service.main.config.clients import ClientsConfig
from patient_service.main.config.tracing import TracingConfig


class HttpClientsProvider(Provider):
    scope: BaseScope | None = Scope.APP

    @provide
    async def report_service_http_client(
        self, config: ClientsConfig, tracing_config: TracingConfig
    ) -> AsyncIterator[ReportServiceHttpClient]:
        client = ReportServiceHttpClient(
            trace_id_header=tracing_config.trace_id_header,
            base_url=config.report_service_url,
            timeout=config.timeout,
        )
        yield client
        await client.aclose()

    @provide
    async def storage_service_http_client(
        self, config: ClientsConfig, tracing_config: TracingConfig
    ) -> AsyncIterator[StorageServiceHttpClient]:
        client = StorageServiceHttpClient(
            trace_id_header=tracing_config.trace_id_header,
            base_url=config.storage_service_url,
            timeout=config.timeout,
        )
        yield client
        await client.aclose()
