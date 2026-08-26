from typing import Any, ClassVar

import httpx
import structlog


_logger: structlog.stdlib.BoundLogger = structlog.stdlib.get_logger(__name__)


class TracedAsyncClient(httpx.AsyncClient):
    _TRACE_ID_KEY: ClassVar[str] = "trace_id"

    def __init__(self, trace_id_header: str, **kwargs: Any) -> None:
        self._trace_id_header: str = trace_id_header
        super().__init__(
            event_hooks={"request": [self._log_request], "response": [self._log_response]},
            **kwargs,
        )

    async def _log_request(self, request: httpx.Request) -> None:
        trace_id: Any = structlog.contextvars.get_contextvars().get(self._TRACE_ID_KEY)
        if trace_id is not None:
            request.headers[self._trace_id_header] = str(trace_id)

        await _logger.ainfo("upstream.request", method=request.method, url=str(request.url))

    async def _log_response(self, response: httpx.Response) -> None:
        await _logger.ainfo(
            "upstream.response",
            method=response.request.method,
            url=str(response.request.url),
            status_code=response.status_code,
        )


class ReportServiceHttpClient(TracedAsyncClient):
    pass


class StorageServiceHttpClient(TracedAsyncClient):
    pass
