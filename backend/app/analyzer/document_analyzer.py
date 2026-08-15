import uuid
import urllib.parse
from typing import Dict, Any, List
from bs4 import BeautifulSoup

from app.models.page import PageMetadata
from app.models.content import (
    NormalizedDocument, DocumentContent, DocumentStatistics, SectionNode,
    HeadingItem, ParagraphItem, ListItem, TableItem, ImageItem, VideoItem,
    AudioItem, LinkItem, FileItem, CodeBlockItem, QuoteItem, EmbedItem
)
from app.cleaners.html_cleaner import HTMLCleaner
from app.cleaners.text_cleaner import TextCleaner
from app.analyzer.heading_detector import HeadingDetector
from app.analyzer.text_detector import TextDetector
from app.analyzer.table_detector import TableDetector
from app.analyzer.image_detector import ImageDetector
from app.analyzer.video_detector import VideoDetector
from app.analyzer.audio_detector import AudioDetector
from app.analyzer.link_detector import LinkDetector
from app.analyzer.file_detector import FileDetector
from app.analyzer.embed_detector import EmbedDetector


class DocumentAnalyzer:
    @staticmethod
    def analyze(html_content: str, raw_metadata: Dict[str, Any], session_id: str = None) -> NormalizedDocument:
        if not session_id:
            session_id = str(uuid.uuid4())

        soup = HTMLCleaner.clean_html(html_content)
        base_url = raw_metadata.get("url", "")

        # Extract page metadata
        title = ""
        title_tag = soup.find("title")
        if title_tag:
            title = TextCleaner.clean_text(title_tag.get_text())

        og_title = soup.find("meta", property="og:title")
        if og_title and og_title.get("content"):
            title = TextCleaner.clean_text(og_title.get("content"))

        description = None
        desc_meta = soup.find("meta", attrs={"name": "description"}) or soup.find("meta", property="og:description")
        if desc_meta and desc_meta.get("content"):
            description = TextCleaner.clean_text(desc_meta.get("content"))

        lang = "en"
        html_tag = soup.find("html")
        if html_tag and html_tag.get("lang"):
            lang = html_tag.get("lang").split("-")[0]

        og_img = None
        og_img_tag = soup.find("meta", property="og:image")
        if og_img_tag and og_img_tag.get("content"):
            og_img = urllib.parse.urljoin(base_url, og_img_tag.get("content"))

        page_meta = PageMetadata(
            url=base_url,
            title=title if title else raw_metadata.get("requested_url", base_url),
            description=description,
            domain=raw_metadata.get("domain", urllib.parse.urlparse(base_url).netloc),
            language=lang,
            status_code=raw_metadata.get("status_code", 200),
            content_type=raw_metadata.get("content_type", "text/html"),
            page_size_bytes=raw_metadata.get("page_size_bytes", len(html_content.encode("utf-8"))),
            fetch_method=raw_metadata.get("fetch_method", "http"),
            fetch_time_seconds=raw_metadata.get("fetch_time_seconds", 0.0),
            og_image=og_img
        )

        # Run Detectors
        headings = HeadingDetector.detect(soup)
        paragraphs = TextDetector.detect_paragraphs(soup)
        lists = TextDetector.detect_lists(soup)
        code_blocks = TextDetector.detect_code_blocks(soup)
        quotes = TextDetector.detect_quotes(soup)

        tables = TableDetector.detect(soup)
        images = ImageDetector.detect(soup, base_url)
        videos = VideoDetector.detect(soup, base_url)
        audio = AudioDetector.detect(soup, base_url)
        links = LinkDetector.detect(soup, base_url)
        files = FileDetector.detect(soup, base_url)
        embeds = EmbedDetector.detect(soup, base_url)

        # Build Section Hierarchy Tree
        structure = DocumentAnalyzer._build_section_tree(
            headings, paragraphs, tables, images, lists, code_blocks, quotes, files
        )

        # Calculate Statistics
        total_elements = (
            len(headings) + len(paragraphs) + len(lists) + len(tables) +
            len(images) + len(videos) + len(audio) + len(links) +
            len(files) + len(code_blocks) + len(quotes) + len(embeds)
        )

        noise_count = sum(
            1 for items in [headings, paragraphs, lists, tables, images, videos, audio, links, files, code_blocks, quotes, embeds]
            for item in items if getattr(item, "is_noise", False)
        )

        stats = DocumentStatistics(
            total_elements=total_elements,
            headings_count=len(headings),
            paragraphs_count=len(paragraphs),
            lists_count=len(lists),
            tables_count=len(tables),
            images_count=len(images),
            videos_count=len(videos),
            audio_count=len(audio),
            links_count=len(links),
            files_count=len(files),
            code_blocks_count=len(code_blocks),
            quotes_count=len(quotes),
            embeds_count=len(embeds),
            noise_count=noise_count
        )

        doc_content = DocumentContent(
            headings=headings,
            paragraphs=paragraphs,
            lists=lists,
            tables=tables,
            images=images,
            videos=videos,
            audio=audio,
            links=links,
            files=files,
            code_blocks=code_blocks,
            quotes=quotes,
            embeds=embeds
        )

        return NormalizedDocument(
            session_id=session_id,
            page=page_meta,
            content=doc_content,
            structure=structure,
            statistics=stats
        )

    @staticmethod
    def _build_section_tree(
        headings: List[HeadingItem],
        paragraphs: List[ParagraphItem],
        tables: List[TableItem],
        images: List[ImageItem],
        lists: List[ListItem],
        code_blocks: List[CodeBlockItem],
        quotes: List[QuoteItem],
        files: List[FileItem]
    ) -> List[SectionNode]:
        """
        Groups content items under hierarchical heading sections.
        """
        root_sections: List[SectionNode] = []
        section_stack: List[SectionNode] = []

        # Default section for items before any heading
        current_section = SectionNode(
            id="sec_overview",
            title="Overview",
            level=1,
            content_ids=[]
        )
        root_sections.append(current_section)
        section_stack.append(current_section)

        sec_counter = 1

        for h in headings:
            new_sec_id = f"sec_{sec_counter:02d}"
            sec_counter += 1

            new_node = SectionNode(
                id=new_sec_id,
                title=h.text,
                level=h.level,
                content_ids=[h.id]
            )
            h.section_id = new_sec_id

            # Pop stack until parent level is strictly smaller than new_node level
            while len(section_stack) > 1 and section_stack[-1].level >= h.level:
                section_stack.pop()

            if section_stack:
                section_stack[-1].children.append(new_node)
            else:
                root_sections.append(new_node)

            section_stack.append(new_node)

        # Attach content items to nearest section
        def attach_items(items):
            for item in items:
                target_sec = section_stack[-1] if section_stack else root_sections[0]
                target_sec.content_ids.append(item.id)
                item.section_id = target_sec.id

        attach_items(paragraphs)
        attach_items(tables)
        attach_items(images)
        attach_items(lists)
        attach_items(code_blocks)
        attach_items(quotes)

        # Clean empty overview if no items were added to it
        if root_sections and root_sections[0].id == "sec_overview" and not root_sections[0].content_ids and not root_sections[0].children:
            root_sections.pop(0)

        return root_sections
