import json
from pathlib import Path
from typing import List

from app.exporters.base import BaseExporter
from app.models.content import NormalizedDocument
from app.models.export import ExportOptions


class JSONExporter(BaseExporter):
    def export(
        self,
        document: NormalizedDocument,
        selected_ids: List[str],
        options: ExportOptions,
        output_path: Path
    ) -> Path:
        selected_set = set(selected_ids) if selected_ids else None
        doc_dict = document.model_dump()

        if selected_set:
            # Filter content to only include selected items
            filtered_content = {}
            for cat_name, items in doc_dict["content"].items():
                filtered_content[cat_name] = [
                    item for item in items if item.get("id") in selected_set
                ]
            doc_dict["content"] = filtered_content

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(doc_dict, f, indent=2, ensure_ascii=False)

        return output_path
