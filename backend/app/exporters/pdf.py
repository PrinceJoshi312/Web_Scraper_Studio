import datetime
from pathlib import Path
from typing import List, Dict, Any

from reportlab.lib.pagesizes import letter, A4, landscape, portrait
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table as RLTable, TableStyle, Image as RLImage, HRFlowable, PageBreak
)
from reportlab.pdfgen import canvas

from app.exporters.base import BaseExporter
from app.models.content import NormalizedDocument
from app.models.export import ExportOptions


class NumberedCanvas(canvas.Canvas):
    """Canvas for adding page numbers and running header/footer."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count):
        self.saveState()
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#64748B"))

        # Footer line
        width, height = self._pagesize
        self.setStrokeColor(colors.HexColor("#E2E8F0"))
        self.setLineWidth(0.5)
        self.line(36, 36, width - 36, 36)

        # Footer text: page numbers & metadata
        footer_text = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(width - 36, 24, footer_text)

        source_info = "Extracted via Web Extractor Studio"
        self.drawString(36, 24, source_info)

        self.restoreState()


class PDFExporter(BaseExporter):
    def export(
        self,
        document: NormalizedDocument,
        selected_ids: List[str],
        options: ExportOptions,
        output_path: Path
    ) -> Path:
        # Determine page size & orientation
        base_size = A4 if options.page_size.upper() == "A4" else letter
        page_size = landscape(base_size) if options.orientation.lower() == "landscape" else portrait(base_size)

        # Margins
        margin = 36 if options.margins == "narrow" else (72 if options.margins == "wide" else 54)

        doc = SimpleDocTemplate(
            str(output_path),
            pagesize=page_size,
            leftMargin=margin,
            rightMargin=margin,
            topMargin=margin,
            bottomMargin=margin + 18
        )

        styles = getSampleStyleSheet()

        # Custom styles
        title_style = ParagraphStyle(
            "DocTitle",
            parent=styles["Title"],
            fontName="Helvetica-Bold",
            fontSize=20,
            leading=24,
            textColor=colors.HexColor("#0F172A"),
            spaceAfter=8
        )
        meta_style = ParagraphStyle(
            "DocMeta",
            parent=styles["Normal"],
            fontName="Helvetica-Oblique",
            fontSize=9,
            textColor=colors.HexColor("#475569"),
            spaceAfter=14
        )
        h1_style = ParagraphStyle(
            "DocH1",
            parent=styles["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=15,
            leading=18,
            textColor=colors.HexColor("#1E293B"),
            spaceBefore=14,
            spaceAfter=6
        )
        h2_style = ParagraphStyle(
            "DocH2",
            parent=styles["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=13,
            leading=16,
            textColor=colors.HexColor("#334155"),
            spaceBefore=10,
            spaceAfter=4
        )
        p_style = ParagraphStyle(
            "DocP",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=10,
            leading=14,
            textColor=colors.HexColor("#1E293B"),
            spaceAfter=6
        )

        story = []

        # Document Header
        story.append(Paragraph(document.page.title or "Extracted Web Content", title_style))

        meta_bits = []
        if options.include_source_url and document.page.url:
            meta_bits.append(f"Source: {document.page.url}")
        if options.include_extraction_date:
            meta_bits.append(f"Date: {datetime.date.today().isoformat()}")
        if meta_bits:
            story.append(Paragraph(" • ".join(meta_bits), meta_style))

        story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#CBD5E1"), spaceAfter=12))

        # Map content by ID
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

        # Process selected items
        processed_count = 0
        for item_id, item in item_map.items():
            if item_id not in selected_set:
                continue

            processed_count += 1

            if item.type == "heading":
                h_style = h1_style if item.level <= 2 else h2_style
                story.append(Paragraph(item.text, h_style))

            elif item.type == "paragraph":
                story.append(Paragraph(item.text, p_style))

            elif item.type == "list":
                for bullet in item.items:
                    story.append(Paragraph(f"• {bullet}", p_style))
                story.append(Spacer(1, 4))

            elif item.type == "table":
                if item.title:
                    story.append(Paragraph(item.title, h2_style))

                table_data = []
                # Header row
                if item.headers:
                    header_row = [
                        Paragraph(f"<b>{h}</b>", ParagraphStyle('TH', parent=p_style, textColor=colors.white, fontName="Helvetica-Bold"))
                        for h in item.headers
                    ]
                    table_data.append(header_row)

                # Data rows
                for r in item.data:
                    row_cells = [Paragraph(str(cell), p_style) for cell in r]
                    table_data.append(row_cells)

                if table_data:
                    # Calculate column widths
                    available_width = doc.width
                    cols_count = max(len(r) for r in table_data)
                    col_width = available_width / max(cols_count, 1)

                    rl_table = RLTable(
                        table_data,
                        colWidths=[col_width] * cols_count,
                        repeatRows=1 if (options.repeat_table_headers and item.headers) else 0
                    )
                    rl_table.setStyle(TableStyle([
                        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1E293B')),
                        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
                        ('TOPPADDING', (0, 0), (-1, -1), 5),
                        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#E2E8F0')),
                        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F8FAFC')])
                    ]))
                    story.append(rl_table)
                    story.append(Spacer(1, 10))

            elif item.type == "quote":
                q_text = f"<i>“{item.text}”</i>"
                if item.author:
                    q_text += f" — <b>{item.author}</b>"
                story.append(Paragraph(q_text, p_style))
                story.append(Spacer(1, 4))

            elif item.type == "code_block":
                code_style = ParagraphStyle('Code', parent=p_style, fontName='Courier', fontSize=9, leading=11, textColor=colors.HexColor('#0F172A'))
                story.append(Paragraph(f"<font color='#0F172A'><pre>{item.code}</pre></font>", code_style))
                story.append(Spacer(1, 6))

        if processed_count == 0:
            story.append(Paragraph("No items selected for export.", p_style))

        doc.build(story, canvasmaker=NumberedCanvas)
        return output_path
