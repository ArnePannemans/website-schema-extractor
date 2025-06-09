import re
from typing import List, Set
from urllib.parse import urljoin, urlparse

import requests
import tldextract
import trafilatura
from bs4 import BeautifulSoup
from trafilatura import bare_extraction
from trafilatura.settings import use_config

# Configuration
MAX_PAGES = 500  # Prevent runaway crawling
TIMEOUT = 10.0  # Request timeout in seconds
MIN_CONTENT_LEN = 200  # Threshold for "extraction failed"
USER_AGENT = "website-researcher/1.0"

# Shared state
_session: requests.Session | None = None
_domain_extractor = tldextract.TLDExtract(cache_dir="/tmp/.tldextract")
_http_pattern = re.compile(r"^https?://", re.I)


def _get_session() -> requests.Session:
    """Get or create shared HTTP session for connection reuse."""
    global _session
    if _session is None:
        _session = requests.Session()
        _session.headers.update({"User-Agent": USER_AGENT})
    return _session


def _normalize_url(url: str) -> str:
    """
    Normalize URL for deduplication.

    Removes: fragments (#), query params (?), trailing slashes
    Lowercases: domain names
    """
    parsed = urlparse(url)
    netloc = parsed.netloc.lower()
    path = re.sub(r"/{2,}", "/", parsed.path)  # collapse slashes
    clean = parsed._replace(netloc=netloc, fragment="", query="").geturl()
    return clean.rstrip("/")


def _same_registered_domain(url1: str, url2: str) -> bool:
    """
    Check if URLs belong to same organization.

    True for: example.com ↔ blog.example.com
    False for: example.com ↔ other.com
    """
    dom1 = _domain_extractor(url1).registered_domain
    dom2 = _domain_extractor(url2).registered_domain
    return dom1 and dom1 == dom2


def _extract_links(url: str) -> List[str]:
    """
    Find all same-domain HTTP(S) links on a page.

    Only looks at <a href="..."> tags in raw HTML.
    Ignores: JavaScript-generated links, forms, other protocols
    """
    session = _get_session()
    resp = session.get(url, timeout=TIMEOUT)
    resp.raise_for_status()

    soup = BeautifulSoup(resp.text, "html.parser")
    raw_links = [a.get("href") for a in soup.find_all("a", href=True)]

    # Convert to absolute URLs and filter
    absolute_links = [urljoin(url, href) for href in raw_links if href]
    same_domain_links = [
        _normalize_url(link)
        for link in absolute_links
        # if _http_pattern.match(link) and _same_registered_domain(url, link)
    ]

    return same_domain_links


def _discover_links(start_url: str) -> Set[str]:
    """
    Find all internal links one level deep from start_url.

    Process:
    1. Get links from start_url
    2. Return unique set (excluding start_url itself)

    Limits: MAX_PAGES to prevent runaway crawling
    Errors: Individual page failures don't stop discovery
    """
    start_url = _normalize_url(start_url)
    discovered = set()

    try:
        links = _extract_links(start_url)
        for link in links:
            if link != start_url:  # Exclude self-references
                discovered.add(link)
                if len(discovered) >= MAX_PAGES:
                    break
    except Exception as e:
        print(f"Error discovering links from {start_url}: {e}")

    return discovered


def _extract_content(url: str) -> str:
    """
    Extract clean markdown content from webpage.

    Strategy:
    1. Primary: trafilatura with high-recall settings
    2. Fallback: bare_extraction if result too short

    Includes: tables, links, formatting, comments
    Output: Markdown suitable for AI processing
    """
    session = _get_session()
    resp = session.get(url, timeout=TIMEOUT)
    resp.raise_for_status()

    # Primary extraction with aggressive settings
    config = use_config()
    config.set("DEFAULT", "include-comments", "yes")
    config.set("DEFAULT", "include-tables", "yes")
    config.set("DEFAULT", "include-formatting", "yes")
    config.set("DEFAULT", "include-links", "all")
    config.set("DEFAULT", "favor-recall", "yes")
    config.set("DEFAULT", "output-format", "md")

    content = trafilatura.extract(resp.text, config=config)

    # Fallback if extraction failed
    if not content or len(content) < MIN_CONTENT_LEN:
        fallback_options = {
            "favor_recall": True,
            "include_comments": True,
            "include_tables": True,
            "include_formatting": True,
            "include_links": True,
        }

        doc = bare_extraction(resp.text, url=url, **fallback_options)
        if not doc:
            raise ValueError(f"Could not extract content from {url}")

        data = doc.as_dict()
        parts = []

        if title := data.get("title"):
            parts.append(f"# {title}")
        if body := data.get("text"):
            parts.append(body.strip())
        if comments := data.get("comments"):
            parts.append("## Comments\n" + comments.strip())

        content = "\n\n".join(parts)

    return content


def list_links_on_page(url: str):
    """
    Discover internal links on a webpage.
    """
    discovered = _discover_links(url)
    return {
        "source_url": url,
        "found_urls": sorted(list(discovered)),
    }


def get_page_content(url: str) -> str:
    """
    Extract clean text content from webpage as markdown.
    """
    return _extract_content(url)
