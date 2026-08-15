from typing import List, Tuple, Optional
from app.cleaners.text_cleaner import TextCleaner


class TableCleaner:
    @staticmethod
    def clean_table_matrix(
        headers: List[str],
        rows: List[List[str]],
        clean_whitespace: bool = True,
        remove_empty_rows: bool = True,
        remove_empty_cols: bool = True
    ) -> Tuple[List[str], List[List[str]]]:
        """
        Cleans a matrix representation of a table.
        Returns (cleaned_headers, cleaned_rows)
        """
        # Clean cell text
        cleaned_headers = [TextCleaner.clean_text(h) for h in headers] if headers else []
        cleaned_rows = [
            [TextCleaner.clean_text(cell) for cell in row]
            for row in rows
        ]

        if not cleaned_rows and not cleaned_headers:
            return [], []

        # Find max columns
        max_cols = max(
            len(cleaned_headers),
            max((len(r) for r in cleaned_rows), default=0)
        )

        if max_cols == 0:
            return [], []

        # Normalize row lengths
        if len(cleaned_headers) < max_cols:
            cleaned_headers.extend([""] * (max_cols - len(cleaned_headers)))

        normalized_rows = []
        for r in cleaned_rows:
            row_copy = list(r)
            if len(row_copy) < max_cols:
                row_copy.extend([""] * (max_cols - len(row_copy)))
            normalized_rows.append(row_copy[:max_cols])

        # Remove empty rows
        if remove_empty_rows:
            normalized_rows = [
                row for row in normalized_rows
                if any(cell != "" for cell in row)
            ]

        # Remove empty columns if requested
        if remove_empty_cols and normalized_rows:
            cols_to_keep = []
            for col_idx in range(max_cols):
                header_val = cleaned_headers[col_idx] if col_idx < len(cleaned_headers) else ""
                has_content = header_val != "" or any(
                    row[col_idx] != "" for row in normalized_rows if col_idx < len(row)
                )
                if has_content:
                    cols_to_keep.append(col_idx)

            if cols_to_keep:
                cleaned_headers = [cleaned_headers[i] for i in cols_to_keep if i < len(cleaned_headers)]
                normalized_rows = [
                    [row[i] for i in cols_to_keep if i < len(row)]
                    for row in normalized_rows
                ]

        # If headers are all blank, use generic Column 1, Column 2...
        if all(h == "" for h in cleaned_headers) and normalized_rows:
            cleaned_headers = [f"Column {i+1}" for i in range(len(normalized_rows[0]))]

        return cleaned_headers, normalized_rows
