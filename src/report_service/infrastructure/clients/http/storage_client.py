from typing import ClassVar, override

import httpx

from report_service.application.dto.enums import ContentType
from report_service.application.dto.file import SaveFileResponse, StoredFileDTO
from report_service.application.errors.upstream import UpstreamServiceError
from report_service.application.interfaces.storage_client import IStorageClient
from report_service.application.types import FileContent, FileName
from report_service.infrastructure.clients.http.base import StorageServiceHttpClient


class HttpStorageClient(IStorageClient):
    _SERVICE_NAME: ClassVar[str] = "storage-service"
    _FILES_PATH: ClassVar[str] = "/files"

    def __init__(self, client: StorageServiceHttpClient) -> None:
        self._client: StorageServiceHttpClient = client

    @override
    async def save_file(
        self,
        name: FileName,
        content: FileContent,
        content_type: ContentType,
    ) -> StoredFileDTO:
        try:
            response: httpx.Response = await self._client.post(
                self._FILES_PATH,
                files={"file": (name, content, content_type.value)},
            )
            response.raise_for_status()
        except httpx.HTTPError as exc:
            raise UpstreamServiceError(service=self._SERVICE_NAME, reason=str(exc)) from exc

        return SaveFileResponse.model_validate(response.json()).file
