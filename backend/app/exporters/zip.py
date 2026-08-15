import zipfile
import json
import urllib.request
from pathlib import Path
from typing import List

from app.exporters.base import BaseExporter
from app.models.content import NormalizedDocument
from app.models.export import ExportOptions
from app.exporters.markdown import MarkdownExporter
from app.exporters.xlsx import XLSXExporter


class ZIPExporter(BaseExporter):
    def export(
        self,
        document: NormalizedDocument,
        selected_ids: List[str],
        options: ExportOptions,
        output_path: Path
    ) -> Path:
        selected_set = set(selected_ids) if selected_ids else None

        with zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED) as zipf:
            # 1. Add Markdown export of selected content
            md_exporter = MarkdownExporter()
            temp_md = output_path.parent / f"extracted_{document.session_id[:8]}.md"
            md_exporter.export(document, selected_ids, options, temp_md)
            if temp_md.exists():
                zipf.write(temp_md, arcname="document.md")
                temp_md.unlink()

            # 2. Add XLSX export if tables selected
            has_tables = any(t.id in selected_set for t in document.content.tables) if selected_set else len(document.content.tables) > 0
            if has_tables:
                xlsx_exporter = XLSXExporter()
                temp_xlsx = output_path.parent / f"tables_{document.session_id[:8]}.xlsx"
                xlsx_exporter.export(document, selected_ids, options, temp_xlsx)
                if temp_xlsx.exists():
                    zipf.write(temp_xlsx, arcname="data_tables.xlsx")
                    temp_xlsx.unlink()

            # 3. Write Manifest JSON
            manifest = {
                "session_id": document.session_id,
                "url": document.page.url,
                "title": document.page.title,
                "domain": document.page.domain,
                "selected_item_count": len(selected_ids) if selected_ids else document.statistics.total_elements,
                "selected_ids": selected_ids
            }
            zipf.writestr("manifest.json", json.dumps(manifest, indent=2))

        return output_path
