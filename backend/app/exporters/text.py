from pathlib import Path
from typing import List

from app.exporters.base import BaseExporter
from app.models.content import NormalizedDocument
from app.models.export import ExportOptions


class TextExporter(BaseExporter):
    def export(
        self,
        document: NormalizedDocument,
        selected_ids: List[str],
        options: ExportOptions,
        output_path: Path
    ) -> Path:
        lines = []
        lines.append(document.page.title or "Extracted Document")
        if document.page.url:
            lines.append(f"Source: {document.page.url}")
        lines.append("=" * 60)
        lines.append("")

        item_map = {}
        all_categories = [
            document.content.headings,
            document.content.paragraphs,
            document.content.lists,
            document.content.tables,
            document.content.images,
            document.content.videos,
            document.content.audio,
            document.content.links,
            document.content.files,
            document.content.code_blocks,
            document.content.quotes,
            document.content.embeds,
        ]
        for cat in all_categories:
            for item in cat:
                item_map[item.id] = item

        selected_set = set(selected_ids) if selected_ids else set(item_map.keys())

        for item_id, item in item_map.items():
            if item_id not in selected_set:
                continue

            if item.type == "heading":
                lines.append(f"\n{item.text.upper()}\n" + "-" * len(item.text))
            elif item.type == "paragraph":
                lines.append(f"{item.text}\n")
            elif item.type == "list":
                for bullet in item.items:
                    lines.append(f"  * {bullet}")
                lines.append("")
            elif item.type == "table":
                if item.title:
                    lines.append(f"\n[TABLE: {item.title}]")
                if item.headers:
                    lines.append(" | ".join(item.headers))
                    lines.append("-" * 40)
                for row in item.data:
                    lines.append(" | ".join(row))
                lines.append("")
            elif item.type == "quote":
                lines.append(f"\"{item.text}\"" + (f" - {item.author}" if item.author else ""))
            elif item.type == "code_block":
                lines.append(f"[CODE]\n{item.code}\n[/CODE]\n")

        with open(output_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))

        return output_path
