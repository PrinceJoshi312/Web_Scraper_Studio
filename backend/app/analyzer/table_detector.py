from typing import List, Optional
from bs4 import BeautifulSoup, Tag

from app.models.content import TableItem
from app.cleaners.text_cleaner import TextCleaner
from app.cleaners.table_cleaner import TableCleaner
from app.cleaners.noise_filter import NoiseFilter


class TableDetector:
    @staticmethod
    def detect(soup: BeautifulSoup) -> List[TableItem]:
        tables: List[TableItem] = []
        table_tags = soup.find_all("table")

        counter = 1
        for tag in table_tags:
            # Extract title / caption
            title = None
            caption_tag = tag.find("caption")
            if caption_tag:
                title = TextCleaner.clean_text(caption_tag.get_text())

            if not title:
                # Look for preceding heading
                prev = tag.find_previous(["h1", "h2", "h3", "h4", "h5", "h6", "p"])
                if prev and prev.name in ["h1", "h2", "h3", "h4", "h5", "h6"]:
                    prev_text = TextCleaner.clean_text(prev.get_text())
                    if prev_text and len(prev_text) < 120:
                        title = prev_text

            # Parse headers
            headers: List[str] = []
            thead = tag.find("thead")
            if thead:
                header_tr = thead.find("tr")
                if header_tr:
                    headers = [TextCleaner.clean_text(th.get_text()) for th in header_tr.find_all(["th", "td"])]

            rows: List[List[str]] = []
            tr_tags = tag.find_all("tr")

            for tr in tr_tags:
                # Skip header rows inside <thead> if we already parsed headers from <thead>
                if thead and tr.parent == thead:
                    continue

                # If first row has <th> tags and no <thead> was found, use it as headers
                ths = tr.find_all("th")
                if ths and not headers and not rows:
                    headers = [TextCleaner.clean_text(th.get_text()) for th in ths]
                    continue

                cells = tr.find_all(["td", "th"])
                if cells:
                    row_data = [TextCleaner.clean_text(cell.get_text()) for cell in cells]
                    if any(cell != "" for cell in row_data):
                        rows.append(row_data)

            # Clean matrix
            cleaned_headers, cleaned_rows = TableCleaner.clean_table_matrix(
                headers=headers,
                rows=rows,
                clean_whitespace=True,
                remove_empty_rows=True,
                remove_empty_cols=True
            )

            # Skip tiny empty tables with 0 rows
            if not cleaned_rows and not cleaned_headers:
                continue

            num_rows = len(cleaned_rows)
            num_cols = len(cleaned_headers) if cleaned_headers else (len(cleaned_rows[0]) if cleaned_rows else 0)

            if num_rows == 0 or num_cols == 0:
                continue

            if not title:
                title = f"Table {counter}"

            is_noise, reason = NoiseFilter.is_parent_noise(tag)

            table_id = f"table_{counter:02d}"
            tables.append(TableItem(
                id=table_id,
                title=title,
                rows=num_rows,
                columns=num_cols,
                headers=cleaned_headers,
                data=cleaned_rows,
                has_headers=len(cleaned_headers) > 0,
                is_noise=is_noise,
                noise_reason=reason
            ))
            counter += 1

        return tables
