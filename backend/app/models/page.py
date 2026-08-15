from typing import Optional
from pydantic import BaseModel, Field


class PageMetadata(BaseModel):
    url: str
    title: str = ""
    description: Optional[str] = None
    domain: str = ""
    language: Optional[str] = "en"
    status_code: int = 200
    content_type: Optional[str] = "text/html"
    page_size_bytes: int = 0
    fetch_method: str = "http"  # "http" or "browser"
    fetch_time_seconds: float = 0.0
    canonical_url: Optional[str] = None
    og_image: Optional[str] = None
