"""
Scraper utility — standalone scraping functions used by ScrapingAgent.
"""
import httpx
from typing import Tuple

HEADERS = {
    "User-Agent": "AI-Video-Pipeline/1.0 (+https://github.com/org/ai-video-pipeline)"
}


def fetch_static(url: str, timeout: int = 30) -> Tuple[str, int]:
    """Fetch a URL using httpx. Returns (html, status_code)."""
    with httpx.Client(headers=HEADERS, timeout=timeout, follow_redirects=True) as client:
        response = client.get(url)
        response.raise_for_status()
        return response.text, response.status_code


def fetch_dynamic(url: str, timeout_ms: int = 60_000) -> str:
    """Fetch a JavaScript-rendered page using Playwright. Returns html."""
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(extra_http_headers=HEADERS)
        page.goto(url, wait_until="networkidle", timeout=timeout_ms)
        html = page.content()
        browser.close()
        return html
