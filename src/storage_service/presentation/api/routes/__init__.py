from fastapi import APIRouter

from storage_service.presentation.api.routes.files import router as files_router
from storage_service.presentation.api.routes.root import router as root_router


__all__: list[str] = ["router"]


router = APIRouter()
router.include_router(root_router)
router.include_router(files_router)
