import urllib.parse
from typing import List, Optional
from bs4 import BeautifulSoup, Tag

from app.models.content import VideoItem
from app.cleaners.text_cleaner import TextCleaner
from app.cleaners.noise_filter import NoiseFilter


class VideoDetector:
    @staticmethod
    def detect(soup: BeautifulSoup, base_url: str) -> List[VideoItem]:
        videos: List[VideoItem] = []
        counter = 1
        seen_urls = set()

        # 1. HTML5 <video> tags
        for tag in soup.find_all("video"):
            src = tag.get("src")
            if not src:
                source_tag = tag.find("source")
                if source_tag:
                    src = source_tag.get("src")

            if not src:
                continue

            absolute_url = urllib.parse.urljoin(base_url, src)
            if absolute_url in seen_urls:
                continue
            seen_urls.add(absolute_url)

            title = TextCleaner.clean_text(tag.get("title", "")) or f"HTML5 Video {counter}"
            is_noise, reason = NoiseFilter.is_parent_noise(tag)

            videos.append(VideoItem(
                id=f"video_{counter:02d}",
                provider="html5",
                url=absolute_url,
                title=title,
                is_noise=is_noise,
                noise_reason=reason
            ))
            counter += 1

        # 2. iframe embeds (YouTube, Vimeo, etc.)
        for iframe in soup.find_all("iframe"):
            src = iframe.get("src") or iframe.get("data-src")
            if not src:
                continue

            absolute_url = urllib.parse.urljoin(base_url, src)
            provider = "embed"
            title = TextCleaner.clean_text(iframe.get("title", ""))
            thumb = None

            if "youtube.com" in absolute_url or "youtu.be" in absolute_url:
                provider = "youtube"
                yt_id = None
                if "embed/" in absolute_url:
                    yt_id = absolute_url.split("embed/")[1].split("?")[0]
                elif "v=" in absolute_url:
                    yt_id = absolute_url.split("v=")[1].split("&")[0]

                if yt_id:
                    thumb = f"https://img.youtube.com/vi/{yt_id}/hqdefault.jpg"
                    if not title:
                        title = f"YouTube Video ({yt_id})"

            elif "vimeo.com" in absolute_url:
                provider = "vimeo"
                if not title:
                    title = "Vimeo Video"

            else:
                # Check if iframe is video-related
                if not any(k in absolute_url.lower() for k in ["video", "embed", "player"]):
                    continue

            if absolute_url in seen_urls:
                continue
            seen_urls.add(absolute_url)

            is_noise, reason = NoiseFilter.is_parent_noise(iframe)

            videos.append(VideoItem(
                id=f"video_{counter:02d}",
                provider=provider,
                url=absolute_url,
                title=title if title else f"Embedded Video {counter}",
                thumbnail_url=thumb,
                is_noise=is_noise,
                noise_reason=reason
            ))
            counter += 1

        return videos
