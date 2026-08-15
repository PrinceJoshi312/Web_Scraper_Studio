import re
from typing import Optional, Tuple
from bs4 import Tag, BeautifulSoup


NOISE_CLASSES_IDS_PATTERNS = [
    r"nav", r"header", r"footer", r"sidebar", r"cookie", r"consent", r"banner",
    r"social", r"share", r"comment", r"related", r"widget", r"ad-", r"ads-",
    r"advertisement", r"newsletter", r"popup", r"modal", r"disclaimer",
    r"copyright", r"breadcrumb", r"menu", r"toolbar", r"privacy"
]

NOISE_REGEX = re.compile("|".join(NOISE_CLASSES_IDS_PATTERNS), re.IGNORECASE)


class NoiseFilter:
    @staticmethod
    def is_noise_element(tag: Optional[Tag]) -> Tuple[bool, Optional[str]]:
        if not tag or not isinstance(tag, Tag):
            return False, None

        # Check tag name
        if tag.name in ["nav", "header", "footer", "aside"]:
            return True, f"semantic tag <{tag.name}>"

        # Check class and id attributes
        classes = " ".join(tag.get("class", [])) if isinstance(tag.get("class"), list) else str(tag.get("class", ""))
        element_id = str(tag.get("id", ""))
        combined = f"{tag.name} {classes} {element_id}".lower()

        match = NOISE_REGEX.search(combined)
        if match:
            return True, f"matches noise pattern '{match.group(0)}'"

        # Check role attributes
        role = tag.get("role", "").lower()
        if role in ["navigation", "banner", "contentinfo", "search"]:
            return True, f"role attribute '{role}'"

        return False, None

    @staticmethod
    def is_parent_noise(tag: Optional[Tag]) -> Tuple[bool, Optional[str]]:
        curr = tag
        depth = 0
        while curr and depth < 6:
            is_noise, reason = NoiseFilter.is_noise_element(curr)
            if is_noise:
                return True, reason
            curr = curr.parent
            depth += 1
        return False, None
