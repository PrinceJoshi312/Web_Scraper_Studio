import time
import urllib.parse
from typing import Dict, Any, Tuple
import requests

from app.core.config import settings
from app.core.logging import logger
from app.fetch.base import BaseFetcher, validate_url, FetchError


class HTTPFetcher(BaseFetcher):
    def __init__(self, timeout: int = settings.DEFAULT_TIMEOUT):
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": settings.USER_AGENT,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
            "Cache-Control": "no-cache",
            "Pragma": "no-cache"
        })

    def fetch(self, url: str) -> Tuple[str, Dict[str, Any]]:
        validated_url = validate_url(url)
        start_time = time.time()

        try:
            logger.info(f"Fetching URL via HTTP: {validated_url}")
            response = self.session.get(
                validated_url,
                timeout=self.timeout,
                allow_redirects=True,
                stream=True
            )

            # Check content length limit
            content_length = response.headers.get("Content-Length")
            if content_length and int(content_length) > settings.MAX_RESPONSE_SIZE:
                raise FetchError(f"Target webpage exceeds maximum allowed size of {settings.MAX_RESPONSE_SIZE / (1024*1024):.1f} MB")

            # Read response body safely
            content_bytes = bytearray()
            for chunk in response.iter_content(chunk_size=65536):
                content_bytes.extend(chunk)
                if len(content_bytes) > settings.MAX_RESPONSE_SIZE:
                    raise FetchError(f"Response exceeded maximum allowed size of {settings.MAX_RESPONSE_SIZE / (1024*1024):.1f} MB")

            elapsed_time = time.time() - start_time
            encoding = response.encoding or response.apparent_encoding or "utf-8"

            try:
                html_text = content_bytes.decode(encoding, errors="replace")
            except Exception:
                html_text = content_bytes.decode("utf-8", errors="replace")

            parsed_url = urllib.parse.urlparse(response.url)

            metadata = {
                "url": response.url,
                "requested_url": validated_url,
                "domain": parsed_url.netloc,
                "status_code": response.status_code,
                "content_type": response.headers.get("Content-Type", "text/html"),
                "page_size_bytes": len(content_bytes),
                "fetch_method": "http",
                "fetch_time_seconds": round(elapsed_time, 3),
            }

            if response.status_code >= 400:
                logger.warning(f"HTTP fetch returned status code {response.status_code} for {validated_url}")

            return html_text, metadata

        except requests.exceptions.Timeout:
            raise FetchError(f"Request to '{validated_url}' timed out after {self.timeout} seconds.")
        except requests.exceptions.SSLError as e:
            raise FetchError(f"SSL certificate verification failed for '{validated_url}': {str(e)}")
        except requests.exceptions.ConnectionError as e:
            raise FetchError(f"Failed to connect to server at '{validated_url}'. Please check if the site is reachable.")
        except FetchError:
            raise
        except Exception as e:
            raise FetchError(f"HTTP fetch failed for '{validated_url}': {str(e)}")
