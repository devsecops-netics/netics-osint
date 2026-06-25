from fastapi import APIRouter
from app.api.v1.endpoints import mentions, keywords, collector

router = APIRouter()
router.include_router(mentions.router)
router.include_router(keywords.router)
router.include_router(collector.router)
