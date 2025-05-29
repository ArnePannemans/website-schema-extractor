# utils/scraper.py
from __future__ import annotations

import trafilatura  # pip install trafilatura[tld]
from trafilatura import bare_extraction
from trafilatura.settings import Extractor, use_config

from .crawler import _get_client


async def fetch_markdown(url: str, timeout: float = 10.0) -> str:
    """
    Download *url* and return a Markdown string with high recall:
    • tables, lists, headers, links
    • fallback to bare_extraction if initial pass is too short
    """
    client = _get_client()
    r = await client.get(url, timeout=timeout)
    r.raise_for_status()
    html = r.text

    # ───── primary extraction (Markdown) ───────────────────────────
    cfg = use_config()
    cfg.set("DEFAULT", "include-comments", "yes")  # grab comment blocks
    cfg.set("DEFAULT", "include-tables", "yes")  # pull in <table> data
    cfg.set("DEFAULT", "include-formatting", "yes")  # keep lists, bold, italics
    cfg.set("DEFAULT", "include-links", "all")  # preserve every link
    cfg.set("DEFAULT", "favor-recall", "yes")  # err on the side of more text
    cfg.set("DEFAULT", "output-format", "md")  # Markdown

    md_text = trafilatura.extract(html, config=cfg)
    # if it failed or is suspiciously short, go to fallback
    if not md_text or len(md_text) < 200:
        # ───── fallback to bare_extraction ─────────────────────────
        # gives you a Document you can inspect or convert yourself
        extractor = Extractor()
        extractor.favor_recall = True
        extractor.include_comments = True
        extractor.include_tables = True
        extractor.include_formatting = True
        extractor.include_links = True

        doc = bare_extraction(html, url=url, options=extractor)
        if not doc:
            raise ValueError("Trafilatura could not extract any content")

        data = doc.as_dict()
        parts: list[str] = []
        if title := data.get("title"):
            parts.append(f"# {title}")
        if body := data.get("text"):
            parts.append(body.strip())
        # include raw comments if any
        if comments := data.get("comments"):
            parts.append("## Comments\n" + comments.strip())
        # you could also pull out data.get("tables") etc.

        md_text = "\n\n".join(parts)

    return md_text
