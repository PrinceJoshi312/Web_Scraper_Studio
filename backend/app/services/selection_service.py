from typing import List
from app.models.content import NormalizedDocument
from app.models.selection import SelectionBasket


class SelectionService:
    @staticmethod
    def apply_preset(doc: NormalizedDocument, preset: str) -> List[str]:
        all_items = []
        categories = [
            doc.content.headings,
            doc.content.paragraphs,
            doc.content.lists,
            doc.content.tables,
            doc.content.images,
            doc.content.videos,
            doc.content.audio,
            doc.content.links,
            doc.content.files,
            doc.content.code_blocks,
            doc.content.quotes,
            doc.content.embeds,
        ]
        for cat in categories:
            for item in cat:
                all_items.append(item)

        preset_lower = preset.lower()

        if preset_lower in ("everything", "all"):
            return [item.id for item in all_items]

        elif preset_lower in ("main_content", "no_noise"):
            return [item.id for item in all_items if not getattr(item, "is_noise", False)]

        elif preset_lower in ("tables_only", "tables"):
            return [item.id for item in doc.content.tables]

        elif preset_lower in ("media_only", "media"):
            return [item.id for item in doc.content.images + doc.content.videos + doc.content.audio]

        elif preset_lower in ("files_only", "files"):
            return [item.id for item in doc.content.files]

        return [item.id for item in all_items if not getattr(item, "is_noise", False)]
