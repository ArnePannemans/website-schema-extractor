import asyncio
import re
from typing import List, Set, Tuple
from urllib.parse import urljoin, urlparse

import httpx
import tldextract
from selectolax.parser import HTMLParser

# Module-level client for reuse between invocations
_client: httpx.AsyncClient | None = None
_EXTRACT = tldextract.TLDExtract(cache_dir="/tmp/.tldextract")
_HTTP_SCHEME = re.compile(r"^https?://", re.I)


def _get_client() -> httpx.AsyncClient:
    """
    Retrieves or initializes a shared httpx.AsyncClient instance.

    This function ensures that a single client instance is reused across multiple
    invocations within the same environment (like a warm Lambda function)
    to leverage connection pooling and reduce overhead.

    Returns:
        An initialized httpx.AsyncClient.
    """
    global _client
    if _client is None:
        _client = httpx.AsyncClient(
            http2=True,
            timeout=httpx.Timeout(
                10.0, connect=5.0
            ),  # give up if page takes > 10s, or >5s to connect
            headers={"User-Agent": "crawl-api/0.1 (+github.com/you)"},
            limits=httpx.Limits(max_keepalive_connections=50, max_connections=100),
            follow_redirects=True,
        )
    return _client


def _normalise(url: str) -> str:
    """Normalize URL for deduping: lowercase host, strip fragment, resolve '.' '..' paths."""
    parsed = urlparse(url)
    netloc = parsed.netloc.lower()
    path = re.sub(r"/{2,}", "/", parsed.path)  # collapse multiple slashes
    clean = parsed._replace(netloc=netloc, fragment="", query="").geturl()
    return clean.rstrip("/")


def _same_domain(seed: str, target: str) -> bool:
    """
    Checks if the target URL belongs to the same registered domain as the seed URL.

    Args:
        seed: The original seed URL.
        target: The target URL to check.

    Returns:
        True if the target URL is on the same registered domain as the seed, False otherwise.
    """
    seed_dom = _EXTRACT(seed).registered_domain
    tgt_dom = _EXTRACT(target).registered_domain
    return seed_dom and seed_dom == tgt_dom


async def _fetch_links(url: str, client: httpx.AsyncClient) -> List[str]:
    """
    Fetch a page and return all same‑domain <a href="…"> links.

    Args:
        url: The URL to fetch.
        client: The httpx client to use for the request.

    Returns:
        A list of normalized same-domain URLs found on the page.
    """
    resp = await client.get(url)
    resp.raise_for_status()

    tree = HTMLParser(resp.text)
    links = [urljoin(url, n.attributes["href"]) for n in tree.css("a[href]")]

    return [
        _normalise(l) for l in links if _HTTP_SCHEME.match(l) and _same_domain(url, l)
    ]


async def crawl_internal(
    seed_url: str, depth: int, max_pages=500, max_concurrency=50
) -> Set[str]:
    """
    Performs an asynchronous web crawl starting from a seed URL.

    It explores links up to a specified depth within the same domain,
    respecting concurrency limits and a maximum page count.

    Args:
        seed_url: The starting URL for the crawl.
        depth: The maximum depth to crawl relative to the seed URL.
        max_pages: The maximum number of unique pages to visit. Defaults to 500.
        max_concurrency: The maximum number of concurrent fetch requests. Defaults to 50.

    Returns:
        A set of unique, normalised URLs discovered during the crawl (excluding the seed URL).
    """
    seed_url = _normalise(seed_url)
    client = _get_client()

    visited: Set[str] = {seed_url}
    discovered: Set[str] = set()

    sem = asyncio.Semaphore(max_concurrency)

    q: asyncio.Queue[Tuple[str, int]] = asyncio.Queue()
    await q.put((seed_url, 1))

    async def worker():
        while True:
            try:
                url, lvl = q.get_nowait()
            except asyncio.QueueEmpty:
                return
            if lvl > depth:
                q.task_done()
                continue
            try:
                async with sem:
                    for link in await _fetch_links(url, client):
                        if link not in visited:
                            visited.add(link)
                            discovered.add(link)
                            if len(visited) < max_pages:
                                await q.put((link, lvl + 1))
            finally:
                q.task_done()

    # Launch workers
    workers = [asyncio.create_task(worker()) for _ in range(max_concurrency)]
    await asyncio.gather(*workers)

    return discovered
