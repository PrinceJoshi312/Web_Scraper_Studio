import urllib.parse
from typing import List, Optional
from bs4 import BeautifulSoup, Tag

from app.models.content import ImageItem
from app.cleaners.text_cleaner import TextCleaner
from app.cleaners.noise_filter import NoiseFilter


class ImageDetector:
    @staticmethod
    def detect(soup: BeautifulSoup, base_url: str) -> List[ImageItem]:
        images: List[ImageItem] = []
        img_tags = soup.find_all("img")

        counter = 1
        seen_srcs = set()

        for tag in img_tags:
            src = tag.get("src") or tag.get("data-src") or tag.get("data-original")
            if not src or src.startswith("data:image"):
                # Skip inline base64 placeholder SVGs/GIFs if desired
                continue

            absolute_src = urllib.parse.urljoin(base_url, src)

            if absolute_src in seen_srcs:
                continue
            seen_srcs.add(absolute_src)

            alt = TextCleaner.clean_text(tag.get("alt", ""))
            title = TextCleaner.clean_text(tag.get("title", ""))

            # Look for <figcaption> if inside <figure>
            caption = None
            if tag.parent and tag.parent.name == "figure":
                fig_cap = tag.parent.find("figcaption")
                if fig_cap:
                    caption = TextCleaner.clean_text(fig_cap.get_text())

            width = None
            height = None
            try:
                if tag.get("width"):
                    width = int(tag.get("width"))
                if tag.get("height"):
                    height = int(tag.get("height"))
            except (ValueError, TypeError):
                pass

            # Extension detection
            parsed_path = urllib.parse.urlparse(absolute_src).path
            ext = parsed_path.split(".")[-1].lower() if "." in parsed_path else None
            if ext not in ["jpg", "jpeg", "png", "gif", "webp", "svg", "bmp", "tiff", "avif"]:
                ext = None

            is_noise, reason = NoiseFilter.is_parent_noise(tag)

            image_id = f"image_{counter:02d}"
            images.append(ImageItem(
                id=image_id,
                src=absolute_src,
                alt=alt if alt else None,
                title=title if title else None,
                caption=caption,
                width=width,
                height=height,
                file_type=ext,
                is_noise=is_noise,
                noise_reason=reason
            ))
            counter += 1

        return images
