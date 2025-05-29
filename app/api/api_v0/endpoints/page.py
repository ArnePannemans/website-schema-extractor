# endpoints/page.py
import asyncio
import os
import time

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, HttpUrl

from ..utils.scraper import fetch_markdown

router = APIRouter(prefix="/get_markdown", tags=["page"])
MAX_TIMEOUT = int(os.getenv("PAGE_TIMEOUT", "15"))  # seconds


class PageRequest(BaseModel):
    url: HttpUrl


class PageResponse(BaseModel):
    url: HttpUrl
    markdown: str
    tokens: int
    duration_ms: float


@router.post("/", response_model=PageResponse)
async def get_markdown(req: PageRequest):
    start = time.monotonic()
    try:
        md_text = await asyncio.wait_for(
            fetch_markdown(str(req.url)),
            timeout=MAX_TIMEOUT,
        )
    except asyncio.TimeoutError:
        raise HTTPException(504, "Fetch timed out")
    except Exception as exc:
        raise HTTPException(502, f"Fetch failed: {exc}")

    dur = (time.monotonic() - start) * 1000
    # Rough token estimate: 4 chars ≈ 1 GPT-token
    tokens = int(len(md_text) / 4)

    return {
        "url": req.url,
        "markdown": md_text,
        "tokens": tokens,
        "duration_ms": dur,
    }
