import re
from typing import Optional


class TextCleaner:
    @staticmethod
    def clean_text(text: Optional[str]) -> str:
        if not text:
            return ""

        # Normalize whitespace (replace non-breaking space, tabs, newlines with single space)
        cleaned = re.sub(r"[\xa0\t\r]+", " ", text)
        cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
        cleaned = re.sub(r"[ ]{2,}", " ", cleaned)

        return cleaned.strip()

    @staticmethod
    def is_empty_or_whitespace(text: Optional[str]) -> bool:
        if not text:
            return True
        return len(TextCleaner.clean_text(text)) == 0
