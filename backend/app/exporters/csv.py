import csv
from pathlib import Path
from typing import List

from app.exporters.base import BaseExporter
from app.models.content import NormalizedDocument
from app.models.export import ExportOptions


class CSVExporter(BaseExporter):
    def export(
        self,
        document: NormalizedDocument,
        selected_ids: List[str],
        options: ExportOptions,
        output_path: Path
    ) -> Path:
        selected_set = set(selected_ids) if selected_ids else None
        selected_tables = [
            t for t in document.content.tables
            if selected_set is None or t.id in selected_set
        ]

        with open(output_path, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)

            if selected_tables:
                for idx, t in enumerate(selected_tables):
                    if t.title:
                        writer.writerow([f"# {t.title}"])
                    if t.headers:
                        writer.writerow(t.headers)
                    for r in t.data:
                        writer.writerow(r)
                    writer.writerow([])  # blank line
            else:
                # Fallback to key-value rows
                writer.writerow(["Type", "ID", "Content"])
                for p in document.content.paragraphs:
                    if selected_set is None or p.id in selected_set:
                        writer.writerow(["paragraph", p.id, p.text])

        return output_path
