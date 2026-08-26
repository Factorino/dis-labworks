from collections.abc import AsyncIterator

from dishka import BaseScope, Provider, Scope, provide

from gateway_service.infrastructure.clients.http.base import (
    AuthServiceHttpClient,
    PatientServiceHttpClient,
)
from gateway_service.main.config.clients import ClientsConfig
from gateway_service.main.config.tracing import TracingConfig


class HttpClientsProvider(Provider):
    scope: BaseScope | None = Scope.APP

    @provide
    async def patient_service_http_client(
        self, config: ClientsConfig, tracing_config: TracingConfig
    ) -> AsyncIterator[PatientServiceHttpClient]:
        client = PatientServiceHttpClient(
            trace_id_header=tracing_config.trace_id_header,
            base_url=config.patient_service_url,
            timeout=config.timeout,
        )
        yield client
        await client.aclose()

    @provide
    async def auth_service_http_client(
        self, config: ClientsConfig, tracing_config: TracingConfig
    ) -> AsyncIterator[AuthServiceHttpClient]:
        client = AuthServiceHttpClient(
            trace_id_header=tracing_config.trace_id_header,
            base_url=config.auth_service_url,
            timeout=config.timeout,
        )
        yield client
        await client.aclose()
