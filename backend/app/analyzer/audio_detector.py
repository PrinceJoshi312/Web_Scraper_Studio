import urllib.parse
from typing import List
from bs4 import BeautifulSoup

from app.models.content import AudioItem
from app.cleaners.text_cleaner import TextCleaner
from app.cleaners.noise_filter import NoiseFilter


class AudioDetector:
    @staticmethod
    def detect(soup: BeautifulSoup, base_url: str) -> List[AudioItem]:
        audio_items: List[AudioItem] = []
        counter = 1
        seen_srcs = set()

        for tag in soup.find_all("audio"):
            src = tag.get("src")
            if not src:
                source_tag = tag.find("source")
                if source_tag:
                    src = source_tag.get("src")

            if not src:
                continue

            abs_url = urllib.parse.urljoin(base_url, src)
            if abs_url in seen_srcs:
                continue
            seen_srcs.add(abs_url)

            title = TextCleaner.clean_text(tag.get("title", "")) or f"Audio Track {counter}"
            is_noise, reason = NoiseFilter.is_parent_noise(tag)

            audio_items.append(AudioItem(
                id=f"audio_{counter:02d}",
                src=abs_url,
                title=title,
                is_noise=is_noise,
                noise_reason=reason
            ))
            counter += 1

        return audio_items
