from fastapi import APIRouter

from gateway_service.presentation.api.routes.auth import auth_router
from gateway_service.presentation.api.routes.proxy import patients_router
from gateway_service.presentation.api.routes.root import router as root_router


__all__: list[str] = ["router"]


router = APIRouter()
router.include_router(root_router)
router.include_router(auth_router)
router.include_router(patients_router)
