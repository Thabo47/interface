from fastapi import APIRouter

from app.api.routes import auth, document_types, health


router = APIRouter(prefix="/api/v1")
router.include_router(health.router)
router.include_router(auth.router)
router.include_router(document_types.router)

