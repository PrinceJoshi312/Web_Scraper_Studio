from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class BaseContentItem(BaseModel):
    id: str
    type: str
    section_id: Optional[str] = None
    is_noise: bool = False
    noise_reason: Optional[str] = None


class HeadingItem(BaseContentItem):
    type: str = "heading"
    level: int  # 1 to 6
    text: str


class ParagraphItem(BaseContentItem):
    type: str = "paragraph"
    text: str
    word_count: int = 0


class ListItem(BaseContentItem):
    type: str = "list"
    list_type: str = "unordered"  # "ordered", "unordered", "definition"
    items: List[str] = Field(default_factory=list)


class TableItem(BaseContentItem):
    type: str = "table"
    title: Optional[str] = None
    rows: int = 0
    columns: int = 0
    headers: List[str] = Field(default_factory=list)
    data: List[List[str]] = Field(default_factory=list)
    caption: Optional[str] = None
    has_headers: bool = True


class ImageItem(BaseContentItem):
    type: str = "image"
    src: str
    alt: Optional[str] = None
    title: Optional[str] = None
    caption: Optional[str] = None
    width: Optional[int] = None
    height: Optional[int] = None
    file_type: Optional[str] = None


class VideoItem(BaseContentItem):
    type: str = "video"
    provider: str = "unknown"  # youtube, vimeo, html5, embed, etc.
    url: str
    title: Optional[str] = None
    thumbnail_url: Optional[str] = None
    duration: Optional[str] = None


class AudioItem(BaseContentItem):
    type: str = "audio"
    src: str
    title: Optional[str] = None


class LinkItem(BaseContentItem):
    type: str = "link"
    href: str
    text: str
    title: Optional[str] = None
    is_external: bool = False


class FileItem(BaseContentItem):
    type: str = "file"
    url: str
    filename: str
    file_type: str  # pdf, docx, xlsx, zip, csv, pptx, etc.
    extension: str
    size_bytes: Optional[int] = None


class CodeBlockItem(BaseContentItem):
    type: str = "code_block"
    code: str
    language: Optional[str] = None


class QuoteItem(BaseContentItem):
    type: str = "quote"
    text: str
    author: Optional[str] = None


class EmbedItem(BaseContentItem):
    type: str = "embed"
    embed_type: str
    url: str
    html: Optional[str] = None


class SectionNode(BaseModel):
    id: str
    title: str
    level: int  # 0 for root/document, 1 for H1, etc.
    content_ids: List[str] = Field(default_factory=list)
    children: List["SectionNode"] = Field(default_factory=list)


SectionNode.model_rebuild()


class DocumentContent(BaseModel):
    headings: List[HeadingItem] = Field(default_factory=list)
    paragraphs: List[ParagraphItem] = Field(default_factory=list)
    lists: List[ListItem] = Field(default_factory=list)
    tables: List[TableItem] = Field(default_factory=list)
    images: List[ImageItem] = Field(default_factory=list)
    videos: List[VideoItem] = Field(default_factory=list)
    audio: List[AudioItem] = Field(default_factory=list)
    links: List[LinkItem] = Field(default_factory=list)
    files: List[FileItem] = Field(default_factory=list)
    code_blocks: List[CodeBlockItem] = Field(default_factory=list)
    quotes: List[QuoteItem] = Field(default_factory=list)
    embeds: List[EmbedItem] = Field(default_factory=list)


class DocumentStatistics(BaseModel):
    total_elements: int = 0
    headings_count: int = 0
    paragraphs_count: int = 0
    lists_count: int = 0
    tables_count: int = 0
    images_count: int = 0
    videos_count: int = 0
    audio_count: int = 0
    links_count: int = 0
    files_count: int = 0
    code_blocks_count: int = 0
    quotes_count: int = 0
    embeds_count: int = 0
    noise_count: int = 0


class NormalizedDocument(BaseModel):
    session_id: str
    page: Any  # PageMetadata
    content: DocumentContent
    structure: List[SectionNode] = Field(default_factory=list)
    statistics: DocumentStatistics
