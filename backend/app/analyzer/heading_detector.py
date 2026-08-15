import urllib.parse
from typing import List, Tuple
from bs4 import BeautifulSoup, Tag

from app.models.content import HeadingItem
from app.cleaners.text_cleaner import TextCleaner
from app.cleaners.noise_filter import NoiseFilter


class HeadingDetector:
    @staticmethod
    def detect(soup: BeautifulSoup) -> List[HeadingItem]:
        headings: List[HeadingItem] = []
        heading_tags = soup.find_all(["h1", "h2", "h3", "h4", "h5", "h6"])

        counter = 1
        for tag in heading_tags:
            text = TextCleaner.clean_text(tag.get_text())
            if not text:
                continue

            try:
                level = int(tag.name[1])
            except (ValueError, IndexError):
                level = 2

            is_noise, reason = NoiseFilter.is_parent_noise(tag)

            heading_id = f"heading_{counter:02d}"
            headings.append(HeadingItem(
                id=heading_id,
                level=level,
                text=text,
                is_noise=is_noise,
                noise_reason=reason
            ))
            counter += 1

        return headings
