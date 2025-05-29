import requests


def list_links_on_page(url: str):
    """
    List all internal sub-urls that that can be found on the page with the given url.
    You can use this function to iterate and explore the sitemap of the website.
    """
    response = requests.post(
        "http://127.0.0.1:8000/api/v0/list_links/",
        json={"url": url, "depth": 1},
        timeout=30,
    )
    response.raise_for_status()
    return response.json()


def get_page_content(url: str):
    """
    Get the textual page content of the page with the given url.
    """
    response = requests.post(
        "http://127.0.0.1:8000/api/v0/get_markdown/",
        json={"url": url},
        timeout=20,
    )
    response.raise_for_status()
    return response.json()["markdown"]
