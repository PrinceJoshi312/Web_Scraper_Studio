import time
import urllib.parse
from typing import Dict, Any, Tuple

from app.core.config import settings
from app.core.logging import logger
from app.fetch.base import BaseFetcher, validate_url, FetchError


class BrowserFetcher(BaseFetcher):
    def __init__(self, timeout: int = settings.DEFAULT_TIMEOUT):
        self.timeout = timeout

    def fetch(self, url: str) -> Tuple[str, Dict[str, Any]]:
        validated_url = validate_url(url)
        start_time = time.time()

        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            raise FetchError("Playwright library is not installed on the server.")

        try:
            logger.info(f"Fetching URL via Browser (Playwright): {validated_url}")
            with sync_playwright() as p:
                browser = p.chromium.launch(
                    headless=True,
                    args=["--no-sandbox", "--disable-setuid-sandbox", "--disable-dev-shm-usage"]
                )
                context = browser.new_context(
                    user_agent=settings.USER_AGENT,
                    viewport={"width": 1280, "height": 800}
                )
                page = context.new_page()

                # Block heavy media during initial fetch if desired, but allow page rendering
                response = page.goto(validated_url, wait_until="domcontentloaded", timeout=self.timeout * 1000)

                # Wait a small bit for dynamic JS execution / hydration
                page.wait_for_timeout(1500)

                html_text = page.content()
                status_code = response.status if response else 200
                final_url = page.url

                browser.close()

                elapsed_time = time.time() - start_time
                parsed_url = urllib.parse.urlparse(final_url)

                metadata = {
                    "url": final_url,
                    "requested_url": validated_url,
                    "domain": parsed_url.netloc,
                    "status_code": status_code,
                    "content_type": "text/html",
                    "page_size_bytes": len(html_text.encode("utf-8")),
                    "fetch_method": "browser",
                    "fetch_time_seconds": round(elapsed_time, 3),
                }

                return html_text, metadata

        except Exception as e:
            err_msg = str(e)
            if "Executable doesn't exist" in err_msg or "browser" in err_msg.lower():
                raise FetchError(f"Playwright browser executable is missing. Run 'playwright install chromium' on server. Details: {err_msg}")
            raise FetchError(f"Browser fetch failed for '{validated_url}': {err_msg}")
