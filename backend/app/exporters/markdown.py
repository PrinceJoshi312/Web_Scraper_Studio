from pathlib import Path
from typing import List

from app.exporters.base import BaseExporter
from app.models.content import NormalizedDocument
from app.models.export import ExportOptions


class MarkdownExporter(BaseExporter):
    def export(
        self,
        document: NormalizedDocument,
        selected_ids: List[str],
        options: ExportOptions,
        output_path: Path
    ) -> Path:
        lines = []

        # Document Header
        lines.append(f"# {document.page.title or 'Extracted Document'}\n")
        if document.page.url:
            lines.append(f"*Source: [{document.page.url}]({document.page.url})*\n")
        lines.append("---\n")

        # Item mapping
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
                prefix = "#" * max(1, min(item.level, 6))
                lines.append(f"{prefix} {item.text}\n")

            elif item.type == "paragraph":
                lines.append(f"{item.text}\n")

            elif item.type == "list":
                for idx, bullet in enumerate(item.items, start=1):
                    if item.list_type == "ordered":
                        lines.append(f"{idx}. {bullet}")
                    else:
                        lines.append(f"* {bullet}")
                lines.append("")

            elif item.type == "table":
                if item.title:
                    lines.append(f"### {item.title}\n")

                if item.headers:
                    lines.append("| " + " | ".join(item.headers) + " |")
                    lines.append("| " + " | ".join(["---"] * len(item.headers)) + " |")

                for row in item.data:
                    lines.append("| " + " | ".join([cell.replace("|", "\\|") for cell in row]) + " |")
                lines.append("")

            elif item.type == "image":
                alt = item.alt or "Image"
                lines.append(f"![{alt}]({item.src})\n")
                if item.caption:
                    lines.append(f"*{item.caption}*\n")

            elif item.type == "quote":
                lines.append(f"> {item.text}")
                if item.author:
                    lines.append(f"> — *{item.author}*")
                lines.append("")

            elif item.type == "code_block":
                lang = item.language or ""
                lines.append(f"```{lang}\n{item.code}\n```\n")

            elif item.type == "link":
                lines.append(f"[{item.text}]({item.href})\n")

            elif item.type == "file":
                lines.append(f"📁 [{item.filename}]({item.url})\n")

        with open(output_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))

        return output_path
