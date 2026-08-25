from fastapi import APIRouter

from patient_service.presentation.api.routes.patient import router as patient_router
from patient_service.presentation.api.routes.reports import router as reports_router
from patient_service.presentation.api.routes.root import router as root_router


__all__: list[str] = ["router"]


router = APIRouter()
router.include_router(root_router)
router.include_router(patient_router)
router.include_router(reports_router)
