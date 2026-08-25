from dishka import BaseScope, Provider, Scope, provide
from fastapi import Request

from storage_service.infrastructure.tracing.http import HTTPTraceProvider
from storage_service.infrastructure.tracing.trace_provider import ITraceProvider, TraceId
from storage_service.main.config.tracing import TracingConfig


class TracingProvider(Provider):
    scope: BaseScope | None = Scope.REQUEST

    @provide
    def trace_provider(self, request: Request, config: TracingConfig) -> ITraceProvider:
        return HTTPTraceProvider(
            request,
            header=config.trace_id_header,
            required=config.trace_id_required,
        )

    @provide
    def trace_id(self, trace_provider: ITraceProvider) -> TraceId:
        return trace_provider.get_trace_id()
