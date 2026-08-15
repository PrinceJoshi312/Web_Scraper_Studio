import urllib.parse
from typing import List
from bs4 import BeautifulSoup

from app.models.content import EmbedItem
from app.cleaners.text_cleaner import TextCleaner
from app.cleaners.noise_filter import NoiseFilter


class EmbedDetector:
    @staticmethod
    def detect(soup: BeautifulSoup, base_url: str) -> List[EmbedItem]:
        embeds: List[EmbedItem] = []
        counter = 1
        seen_urls = set()

        for tag in soup.find_all(["embed", "object", "iframe"]):
            src = tag.get("src") or tag.get("data")
            if not src:
                continue

            abs_url = urllib.parse.urljoin(base_url, src)

            # Skip youtube/vimeo which are video embeds
            if any(k in abs_url for k in ["youtube.com", "youtu.be", "vimeo.com"]):
                continue

            if abs_url in seen_urls:
                continue
            seen_urls.add(abs_url)

            embed_type = tag.name
            is_noise, reason = NoiseFilter.is_parent_noise(tag)

            embed_id = f"embed_{counter:02d}"
            embeds.append(EmbedItem(
                id=embed_id,
                embed_type=embed_type,
                url=abs_url,
                is_noise=is_noise,
                noise_reason=reason
            ))
            counter += 1

        return embeds
