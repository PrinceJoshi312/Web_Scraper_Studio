from bs4 import BeautifulSoup, Comment
from typing import Optional


class HTMLCleaner:
    @staticmethod
    def clean_html(html_content: str) -> BeautifulSoup:
        """
        Parses raw HTML string and removes non-content elements like scripts, styles, inline noise.
        Returns a cleaned BeautifulSoup object.
        """
        soup = BeautifulSoup(html_content, "lxml")

        # Remove script, style, noscript, svg icons, template elements
        for tag in soup(["script", "style", "noscript", "template", "svg", "style", "link"]):
            tag.decompose()

        # Remove HTML comments
        for comment in soup.find_all(string=lambda s: isinstance(s, Comment)):
            comment.extract()

        return soup
