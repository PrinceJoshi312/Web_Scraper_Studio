import urllib.parse
from typing import List
from bs4 import BeautifulSoup

from app.models.content import LinkItem
from app.cleaners.text_cleaner import TextCleaner
from app.cleaners.noise_filter import NoiseFilter


class LinkDetector:
    @staticmethod
    def detect(soup: BeautifulSoup, base_url: str) -> List[LinkItem]:
        links: List[LinkItem] = []
        counter = 1
        seen_urls = set()

        base_domain = urllib.parse.urlparse(base_url).netloc.lower()

        for a_tag in soup.find_all("a", href=True):
            href = a_tag.get("href", "").strip()
            if not href or href.startswith("#") or href.startswith("javascript:") or href.startswith("mailto:") or href.startswith("tel:"):
                continue

            abs_url = urllib.parse.urljoin(base_url, href)
            if abs_url in seen_urls:
                continue
            seen_urls.add(abs_url)

            text = TextCleaner.clean_text(a_tag.get_text())
            if not text:
                text = abs_url

            link_domain = urllib.parse.urlparse(abs_url).netloc.lower()
            is_external = link_domain != base_domain and bool(link_domain)

            is_noise, reason = NoiseFilter.is_parent_noise(a_tag)

            link_id = f"link_{counter:02d}"
            links.append(LinkItem(
                id=link_id,
                href=abs_url,
                text=text,
                title=TextCleaner.clean_text(a_tag.get("title")),
                is_external=is_external,
                is_noise=is_noise,
                noise_reason=reason
            ))
            counter += 1

        return links
