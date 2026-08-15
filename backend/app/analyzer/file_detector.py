import urllib.parse
import os
from typing import List
from bs4 import BeautifulSoup

from app.models.content import FileItem
from app.cleaners.text_cleaner import TextCleaner
from app.cleaners.noise_filter import NoiseFilter

FILE_EXTENSIONS_MAP = {
    "pdf": "pdf",
    "doc": "docx",
    "docx": "docx",
    "xls": "xlsx",
    "xlsx": "xlsx",
    "csv": "csv",
    "ppt": "pptx",
    "pptx": "pptx",
    "zip": "zip",
    "rar": "zip",
    "7z": "zip",
    "tar": "zip",
    "gz": "zip",
    "txt": "txt"
}


class FileDetector:
    @staticmethod
    def detect(soup: BeautifulSoup, base_url: str) -> List[FileItem]:
        files: List[FileItem] = []
        counter = 1
        seen_urls = set()

        base_domain = urllib.parse.urlparse(base_url).netloc

        for a_tag in soup.find_all("a", href=True):
            href = a_tag.get("href", "").strip()
            if not href or href.startswith("#") or href.startswith("javascript:"):
                continue

            abs_url = urllib.parse.urljoin(base_url, href)
            parsed_path = urllib.parse.urlparse(abs_url).path
            ext = os.path.splitext(parsed_path)[1].lstrip(".").lower()

            if ext in FILE_EXTENSIONS_MAP:
                if abs_url in seen_urls:
                    continue
                seen_urls.add(abs_url)

                filename = os.path.basename(parsed_path) or f"document_{counter}.{ext}"
                file_type = FILE_EXTENSIONS_MAP[ext]
                link_text = TextCleaner.clean_text(a_tag.get_text())

                is_noise, reason = NoiseFilter.is_parent_noise(a_tag)

                file_id = f"file_{counter:02d}"
                files.append(FileItem(
                    id=file_id,
                    url=abs_url,
                    filename=filename if filename else link_text,
                    file_type=file_type,
                    extension=ext,
                    is_noise=is_noise,
                    noise_reason=reason
                ))
                counter += 1

        return files
