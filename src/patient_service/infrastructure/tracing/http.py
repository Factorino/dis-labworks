from typing import override
from uuid import uuid4

from fastapi import Request

from patient_service.infrastructure.tracing.errors import MissingTraceIdError
from patient_service.infrastructure.tracing.trace_provider import ITraceProvider, TraceId


class HTTPTraceProvider(ITraceProvider):
    def __init__(self, request: Request, header: str, required: bool) -> None:
        self._request: Request = request
        self._header: str = header
        self._required: bool = required

    @override
    def get_trace_id(self) -> TraceId:
        raw_trace_id: str | None = self._request.headers.get(self._header)

        if raw_trace_id is None and self._required:
            raise MissingTraceIdError(header=self._header)

        return TraceId(raw_trace_id or uuid4().hex)
