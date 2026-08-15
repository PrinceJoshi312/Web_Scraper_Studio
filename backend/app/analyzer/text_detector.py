from typing import List, Tuple
from bs4 import BeautifulSoup, Tag

from app.models.content import ParagraphItem, ListItem, CodeBlockItem, QuoteItem
from app.cleaners.text_cleaner import TextCleaner
from app.cleaners.noise_filter import NoiseFilter


class TextDetector:
    @staticmethod
    def detect_paragraphs(soup: BeautifulSoup) -> List[ParagraphItem]:
        paragraphs: List[ParagraphItem] = []
        p_tags = soup.find_all("p")

        counter = 1
        for tag in p_tags:
            text = TextCleaner.clean_text(tag.get_text())
            if not text or len(text) < 3:
                continue

            is_noise, reason = NoiseFilter.is_parent_noise(tag)

            p_id = f"paragraph_{counter:02d}"
            words = len(text.split())

            paragraphs.append(ParagraphItem(
                id=p_id,
                text=text,
                word_count=words,
                is_noise=is_noise,
                noise_reason=reason
            ))
            counter += 1

        return paragraphs

    @staticmethod
    def detect_lists(soup: BeautifulSoup) -> List[ListItem]:
        lists: List[ListItem] = []
        list_tags = soup.find_all(["ul", "ol", "dl"])

        counter = 1
        for tag in list_tags:
            # Avoid nested list duplicates if parent list is already processed
            list_type = "ordered" if tag.name == "ol" else ("definition" if tag.name == "dl" else "unordered")
            items = []

            if tag.name == "dl":
                dts = tag.find_all("dt")
                dds = tag.find_all("dd")
                for dt, dd in zip(dts, dds):
                    t = TextCleaner.clean_text(dt.get_text())
                    d = TextCleaner.clean_text(dd.get_text())
                    if t:
                        items.append(f"{t}: {d}" if d else t)
            else:
                for li in tag.find_all("li", recursive=False):
                    t = TextCleaner.clean_text(li.get_text())
                    if t:
                        items.append(t)

            if not items:
                continue

            is_noise, reason = NoiseFilter.is_parent_noise(tag)

            list_id = f"list_{counter:02d}"
            lists.append(ListItem(
                id=list_id,
                list_type=list_type,
                items=items,
                is_noise=is_noise,
                noise_reason=reason
            ))
            counter += 1

        return lists

    @staticmethod
    def detect_code_blocks(soup: BeautifulSoup) -> List[CodeBlockItem]:
        blocks: List[CodeBlockItem] = []
        pre_tags = soup.find_all(["pre", "code"])

        counter = 1
        seen_texts = set()
        for tag in pre_tags:
            # If <code> is inside <pre>, skip <code> tag to avoid duplicate
            if tag.name == "code" and tag.parent and tag.parent.name == "pre":
                continue

            code_text = tag.get_text()
            if not code_text or len(code_text.strip()) < 2:
                continue

            cleaned_code = code_text.strip()
            if cleaned_code in seen_texts:
                continue
            seen_texts.add(cleaned_code)

            # Detect language from class attribute (e.g., class="language-python")
            lang = None
            classes = tag.get("class", [])
            for c in classes:
                if c.startswith("language-") or c.startswith("lang-"):
                    lang = c.split("-")[-1]
                    break

            is_noise, reason = NoiseFilter.is_parent_noise(tag)

            code_id = f"code_{counter:02d}"
            blocks.append(CodeBlockItem(
                id=code_id,
                code=cleaned_code,
                language=lang,
                is_noise=is_noise,
                noise_reason=reason
            ))
            counter += 1

        return blocks

    @staticmethod
    def detect_quotes(soup: BeautifulSoup) -> List[QuoteItem]:
        quotes: List[QuoteItem] = []
        blockquote_tags = soup.find_all("blockquote")

        counter = 1
        for tag in blockquote_tags:
            text = TextCleaner.clean_text(tag.get_text())
            if not text:
                continue

            author = None
            cite_tag = tag.find(["cite", "footer"])
            if cite_tag:
                author = TextCleaner.clean_text(cite_tag.get_text())

            is_noise, reason = NoiseFilter.is_parent_noise(tag)

            quote_id = f"quote_{counter:02d}"
            quotes.append(QuoteItem(
                id=quote_id,
                text=text,
                author=author,
                is_noise=is_noise,
                noise_reason=reason
            ))
            counter += 1

        return quotes
