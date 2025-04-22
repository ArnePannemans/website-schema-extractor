import asyncio
import os
import time
from typing import List

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, HttpUrl

from ..utils.crawler import crawl_internal

router = APIRouter(prefix="/list_links", tags=["crawl"])

MAX_DEPTH = int(os.getenv("MAX_DEPTH", "3"))
MAX_TIMEOUT = int(os.getenv("MAX_TIMEOUT", "25"))  # seconds


class CrawlRequest(BaseModel):
    url: HttpUrl
    depth: int = 1


class CrawlResponse(BaseModel):
    source_url: HttpUrl
    found_urls: List[HttpUrl]
    count: int
    duration_ms: float


@router.post("/", response_model=CrawlResponse)
async def crawl_url(req: CrawlRequest):
    """
    Accepts a URL and depth, performs a web crawl, and returns found internal links.

    Args:
        req: CrawlRequest containing the URL and desired crawl depth.

    Raises:
        HTTPException(400): If the requested depth is outside the allowed range.
        HTTPException(504): If the crawl operation times out.
        HTTPException(502): If the crawl operation fails for other reasons.

    Returns:
        CrawlResponse containing the source URL, found URLs, count, and duration.
    """
    if req.depth < 1 or req.depth > MAX_DEPTH:
        raise HTTPException(status_code=400, detail=f"depth must be 1-{MAX_DEPTH}")

    start_time = time.monotonic()
    try:
        urls = await asyncio.wait_for(
            crawl_internal(str(req.url), req.depth), timeout=MAX_TIMEOUT
        )
    except asyncio.TimeoutError:
        raise HTTPException(504, "Crawl timed out")
    except Exception as exc:
        raise HTTPException(502, f"Crawl failed: {exc}")

    end_time = time.monotonic()
    duration_ms = (end_time - start_time) * 1000

    return {
        "source_url": req.url,
        "found_urls": sorted(urls),
        "count": len(urls),
        "duration_ms": duration_ms,
    }
