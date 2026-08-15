import datetime
from pathlib import Path
from typing import List
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

from app.exporters.base import BaseExporter
from app.models.content import NormalizedDocument
from app.models.export import ExportOptions


def set_cell_background(cell, fill_color: str):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), fill_color)
    tcPr.append(shd)


class DOCXExporter(BaseExporter):
    def export(
        self,
        document: NormalizedDocument,
        selected_ids: List[str],
        options: ExportOptions,
        output_path: Path
    ) -> Path:
        doc = Document()

        # Set default styles
        style = doc.styles['Normal']
        font = style.font
        font.name = 'Calibri'
        font.size = Pt(11)
        font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)

        # Document Title
        title_p = doc.add_heading(level=0)
        run = title_p.add_run(document.page.title or "Extracted Web Content")
        run.font.size = Pt(22)
        run.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)
        run.bold = True

        # Metadata
        meta_bits = []
        if options.include_source_url and document.page.url:
            meta_bits.append(f"Source: {document.page.url}")
        if options.include_extraction_date:
            meta_bits.append(f"Date: {datetime.date.today().isoformat()}")
        if meta_bits:
            meta_p = doc.add_paragraph(" • ".join(meta_bits))
            meta_p.runs[0].font.size = Pt(9)
            meta_p.runs[0].font.italic = True
            meta_p.runs[0].font.color.rgb = RGBColor(0x64, 0x74, 0x8B)

        doc.add_paragraph()  # spacing

        # Map content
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
                lvl = min(max(item.level, 1), 4)
                h = doc.add_heading(item.text, level=lvl)
                h.style.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)

            elif item.type == "paragraph":
                doc.add_paragraph(item.text)

            elif item.type == "list":
                for bullet in item.items:
                    doc.add_paragraph(bullet, style='List Bullet')

            elif item.type == "table":
                if item.title:
                    doc.add_heading(item.title, level=3)

                total_rows = len(item.data) + (1 if item.headers else 0)
                cols_count = max(len(item.headers), max((len(r) for r in item.data), default=0))

                if total_rows > 0 and cols_count > 0:
                    docx_table = doc.add_table(rows=total_rows, cols=cols_count)
                    docx_table.style = 'Table Grid'

                    row_idx = 0
                    if item.headers:
                        hdr_cells = docx_table.rows[0].cells
                        for c_idx, h_text in enumerate(item.headers):
                            if c_idx < len(hdr_cells):
                                hdr_cells[c_idx].text = h_text
                                set_cell_background(hdr_cells[c_idx], "1E293B")
                                p = hdr_cells[c_idx].paragraphs[0]
                                p.runs[0].font.bold = True
                                p.runs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
                        row_idx = 1

                    for r in item.data:
                        row_cells = docx_table.rows[row_idx].cells
                        for c_idx, cell_val in enumerate(r):
                            if c_idx < len(row_cells):
                                row_cells[c_idx].text = str(cell_val)
                        row_idx += 1

                    doc.add_paragraph()  # spacing after table

            elif item.type == "quote":
                p = doc.add_paragraph(style='Quote')
                p.add_run(f"“{item.text}”")
                if item.author:
                    p.add_run(f" — {item.author}").bold = True

            elif item.type == "code_block":
                p = doc.add_paragraph()
                run = p.add_run(item.code)
                run.font.name = 'Consolas'
                run.font.size = Pt(9.5)

        doc.save(str(output_path))
        return output_path
