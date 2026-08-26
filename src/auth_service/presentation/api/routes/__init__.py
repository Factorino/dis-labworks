from fastapi import APIRouter

from auth_service.presentation.api.routes.auth import router as auth_router
from auth_service.presentation.api.routes.root import router as root_router


__all__: list[str] = ["router"]


router = APIRouter()
router.include_router(root_router)
router.include_router(auth_router)
