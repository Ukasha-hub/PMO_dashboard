from fastapi import APIRouter
from app.api.v1.endpoints import health, gantt, subprojects, projects, dashboard

# Create the main router for v1
router = APIRouter()

# Include all endpoint routers
router.include_router(health.router, prefix="/api/v1", tags=["health"])
router.include_router(gantt.router, prefix="/api/v1", tags=["gantt"])
router.include_router(subprojects.router, prefix="/api/v1", tags=["subprojects"])
router.include_router(projects.router, prefix="/api/v1", tags=["projects"])
router.include_router(dashboard.router, prefix="/api/v1", tags=["dashboard"])


__all__ = ["router"]