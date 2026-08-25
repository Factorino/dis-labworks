from typing import Annotated

from dishka.integrations.fastapi import DishkaRoute, FromDishka
from fastapi import APIRouter, File, Response, UploadFile, status

from storage_service.application.interactors.delete_file import DeleteFile, DeleteFileRequest
from storage_service.application.interactors.get_file import (
    GetFile,
    GetFileRequest,
    GetFileResponse,
)
from storage_service.application.interactors.list_files import ListFiles, ListFilesResponse
from storage_service.application.interactors.save_file import (
    SaveFile,
    SaveFileRequest,
    SaveFileResponse,
)
from storage_service.domain.types import FileContent


router = APIRouter(prefix="/files", tags=["Files"], route_class=DishkaRoute)


@router.post("", status_code=status.HTTP_201_CREATED)
async def save_file(
    interactor: FromDishka[SaveFile],
    file: Annotated[UploadFile, File(description="File to store")],
) -> SaveFileResponse:
    content = FileContent(await file.read())
    request = SaveFileRequest(name=file.filename or "", content=content)
    return await interactor.execute(request)


@router.get("")
async def list_files(interactor: FromDishka[ListFiles]) -> ListFilesResponse:
    return await interactor.execute()


@router.get("/{name}", response_class=Response)
async def download_file(name: str, interactor: FromDishka[GetFile]) -> Response:
    result: GetFileResponse = await interactor.execute(GetFileRequest(name=name))
    return Response(
        content=result.content,
        media_type=result.file.content_type,
        headers={"Content-Disposition": f'attachment; filename="{result.file.name}"'},
    )


@router.delete("/{name}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_file(name: str, interactor: FromDishka[DeleteFile]) -> None:
    await interactor.execute(DeleteFileRequest(name=name))
