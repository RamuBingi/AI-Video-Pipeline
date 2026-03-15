import logging
import urllib.robotparser
from urllib.parse import urlparse

import httpx

from agents.base_agent import BaseAgent, AgentError

logger = logging.getLogger(__name__)

HEADERS = {
    "User-Agent": "AI-Video-Pipeline/1.0 (+https://github.com/org/ai-video-pipeline)"
}


class ScrapingAgent(BaseAgent):
    """
    Stage 1 — Scrape Content.
    Uses httpx for static pages; falls back to Playwright for JS-rendered content.
    Respects robots.txt.
    """

    def run(self, input_data: dict) -> dict:
        config = input_data.get("config", {})
        url = config.get("scraping_url", "")

        if not url:
            raise AgentError("No scraping_url in pipeline config")

        # Check robots.txt
        if not self._is_allowed(url):
            raise AgentError(f"Scraping disallowed by robots.txt for {url}")

        # Try static HTTP first
        try:
            html, status_code = self._fetch_static(url)
            logger.info(f"Scraped {url} (static, HTTP {status_code})")
            return {"raw_html": html, "scrape_url": url, "http_status": status_code}
        except Exception as e:
            logger.warning(f"Static fetch failed ({e}), trying Playwright")

        # Fallback to Playwright
        try:
            html = self._fetch_dynamic(url)
            logger.info(f"Scraped {url} (Playwright)")
            return {"raw_html": html, "scrape_url": url, "http_status": 200}
        except Exception as e:
            raise AgentError(f"Failed to scrape {url}: {e}")

    def _is_allowed(self, url: str) -> bool:
        try:
            parsed = urlparse(url)
            robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"
            rp = urllib.robotparser.RobotFileParser(robots_url)
            rp.read()
            return rp.can_fetch(HEADERS["User-Agent"], url)
        except Exception:
            return True  # Permissive if robots.txt unavailable

    def _fetch_static(self, url: str) -> tuple[str, int]:
        with httpx.Client(headers=HEADERS, timeout=30, follow_redirects=True) as client:
            response = client.get(url)
            response.raise_for_status()
            return response.text, response.status_code

    def _fetch_dynamic(self, url: str) -> str:
        from playwright.sync_api import sync_playwright

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page(extra_http_headers=HEADERS)
            page.goto(url, wait_until="networkidle", timeout=60_000)
            html = page.content()
            browser.close()
            return html
