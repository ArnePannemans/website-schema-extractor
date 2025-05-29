"""API v0 routes."""

from fastapi import APIRouter

from .endpoints import crawl, page

router = APIRouter()

router.include_router(crawl.router, tags=["crawl"])
router.include_router(page.router, tags=["page"])


@router.get("/", tags=["status"])
async def root():
    """Basic API health check and information endpoint."""
    return {"status": "ok", "message": "URL Crawler API v0", "version": "0.0.1"}
