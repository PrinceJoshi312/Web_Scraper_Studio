import abc
import ipaddress
import urllib.parse
from typing import Dict, Any, Tuple, Optional


class URLValidationError(ValueError):
    pass


class FetchError(RuntimeError):
    pass


def validate_url(url: str) -> str:
    if not url or not isinstance(url, str):
        raise URLValidationError("URL cannot be empty.")

    url = url.strip()
    parsed_initial = urllib.parse.urlparse(url)
    if not parsed_initial.scheme:
        url = "https://" + url

    parsed = urllib.parse.urlparse(url)
    if parsed.scheme not in ("http", "https"):
        raise URLValidationError(f"Unsupported URL scheme '{parsed.scheme}'. Only HTTP and HTTPS are allowed.")

    hostname = parsed.hostname
    if not hostname:
        raise URLValidationError("Invalid URL: missing hostname.")

    # Block localhost & private network access for basic SSRF protection
    lower_host = hostname.lower()
    if lower_host in ("localhost", "127.0.0.1", "0.0.0.0", "::1", "169.254.169.254"):
        raise URLValidationError(f"Access to local host '{hostname}' is restricted.")

    try:
        ip = ipaddress.ip_address(hostname)
        if ip.is_private or ip.is_loopback or ip.is_link_local:
            raise URLValidationError(f"Access to private IP range '{hostname}' is restricted.")
    except ValueError:
        # Hostname is a domain name, not an IP address
        pass

    return url


class BaseFetcher(abc.ABC):
    @abc.abstractmethod
    def fetch(self, url: str) -> Tuple[str, Dict[str, Any]]:
        """
        Fetches webpage content for the given URL.
        Returns a tuple of (html_content: str, metadata: dict)
        """
        pass
