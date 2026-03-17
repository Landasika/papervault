from fastapi import APIRouter

from app.api.v1.activities import router as activities_router
from app.api.v1.collections import router as collections_router
from app.api.v1.health import router as health_router
from app.api.v1.papers import router as papers_router
from app.api.v1.stats import router as stats_router
from app.api.v1.tags import router as tags_router

router = APIRouter()
router.include_router(health_router)
router.include_router(papers_router)
router.include_router(tags_router)
router.include_router(collections_router)
router.include_router(activities_router)
router.include_router(stats_router)
