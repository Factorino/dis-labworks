from typing import ClassVar, NoReturn, override

import httpx

from patient_service.application.dto.enums import ContentType
from patient_service.application.dto.storage import ReportFileResponse, ReportFilesResponse
from patient_service.application.errors.base import NotFoundError
from patient_service.application.errors.upstream import UpstreamServiceError
from patient_service.application.interfaces.storage_client import IStorageClient
from patient_service.application.types import FileContent, FileSize
from patient_service.infrastructure.clients.http.base import StorageServiceHttpClient


class HttpStorageClient(IStorageClient):
    _SERVICE_NAME: ClassVar[str] = "storage-service"
    _ENTITY_NAME: ClassVar[str] = "Report file"

    def __init__(self, client: StorageServiceHttpClient) -> None:
        self._client: StorageServiceHttpClient = client

    @override
    async def list_files(self) -> ReportFilesResponse:
        response: httpx.Response = await self._request("GET", "/files")
        return ReportFilesResponse.model_validate(response.json())

    @override
    async def get_file(self, name: str) -> ReportFileResponse:
        response: httpx.Response = await self._request("GET", f"/files/{name}")
        content: FileContent = FileContent(response.content)
        return ReportFileResponse(
            name=name,
            size=FileSize(len(content)),
            content_type=self._content_type(response),
            content=content,
        )

    def _content_type(self, response: httpx.Response) -> ContentType:
        raw: str = response.headers.get("content-type", "").partition(";")[0].strip()
        try:
            return ContentType(raw)
        except ValueError:
            return ContentType.CSV

    async def _request(self, method: str, path: str) -> httpx.Response:
        try:
            response: httpx.Response = await self._client.request(method, path)
            response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            self._reraise(exc, path)
        except httpx.HTTPError as exc:
            raise UpstreamServiceError(service=self._SERVICE_NAME, reason=str(exc)) from exc

        return response

    def _reraise(self, exc: httpx.HTTPStatusError, path: str) -> NoReturn:
        # A missing file is the client's mistake, not a broken upstream — keep it a 404
        # instead of collapsing it into the generic 502.
        if exc.response.status_code == httpx.codes.NOT_FOUND:
            raise NotFoundError(
                entity=self._ENTITY_NAME, uid=path.removeprefix("/files/")
            ) from exc

        raise UpstreamServiceError(service=self._SERVICE_NAME, reason=str(exc)) from exc
