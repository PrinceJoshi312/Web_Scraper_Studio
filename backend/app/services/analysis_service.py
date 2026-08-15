from typing import Dict, Optional
from app.fetch.http_fetcher import HTTPFetcher
from app.fetch.browser_fetcher import BrowserFetcher
from app.fetch.base import FetchError
from app.analyzer.document_analyzer import DocumentAnalyzer
from app.models.content import NormalizedDocument
from app.core.logging import logger

# In-memory document cache for active sessions
SESSION_CACHE: Dict[str, NormalizedDocument] = {}


class AnalysisService:
    @staticmethod
    def analyze_url(url: str, force_browser: bool = False) -> NormalizedDocument:
        http_fetcher = HTTPFetcher()
        browser_fetcher = BrowserFetcher()

        html_text = ""
        metadata = {}
        fetch_error = None

        if not force_browser:
            try:
                html_text, metadata = http_fetcher.fetch(url)
            except FetchError as e:
                logger.warning(f"HTTP fetch failed, attempting Playwright browser fallback: {str(e)}")
                fetch_error = e

        # Fallback to Playwright browser if force_browser=True, HTTP failed, or HTTP returned minimal content
        if force_browser or fetch_error or len(html_text.strip()) < 500:
            try:
                html_text, metadata = browser_fetcher.fetch(url)
            except FetchError as b_err:
                if fetch_error:
                    raise FetchError(f"HTTP fetch failed: {str(fetch_error)}. Browser fallback also failed: {str(b_err)}")
                raise b_err

        doc = DocumentAnalyzer.analyze(html_text, metadata)
        SESSION_CACHE[doc.session_id] = doc
        return doc

    @staticmethod
    def get_document(session_id: str) -> Optional[NormalizedDocument]:
        return SESSION_CACHE.get(session_id)
