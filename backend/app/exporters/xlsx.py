from pathlib import Path
from typing import List
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

from app.exporters.base import BaseExporter
from app.models.content import NormalizedDocument
from app.models.export import ExportOptions


class XLSXExporter(BaseExporter):
    def export(
        self,
        document: NormalizedDocument,
        selected_ids: List[str],
        options: ExportOptions,
        output_path: Path
    ) -> Path:
        wb = openpyxl.Workbook()
        # remove default sheet
        default_sheet = wb.active

        selected_set = set(selected_ids) if selected_ids else None
        selected_tables = [
            t for t in document.content.tables
            if selected_set is None or t.id in selected_set
        ]

        header_fill = PatternFill(start_color="1E293B", end_color="1E293B", fill_type="solid")
        header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
        cell_font = Font(name="Calibri", size=11)
        thin_border = Border(
            left=Side(style='thin', color='E2E8F0'),
            right=Side(style='thin', color='E2E8F0'),
            top=Side(style='thin', color='E2E8F0'),
            bottom=Side(style='thin', color='E2E8F0')
        )

        if not selected_tables:
            # Export all content in single overview sheet
            ws = wb.create_sheet(title="Overview")
            ws.append(["Type", "Title / Content", "Metadata"])
            ws.cell(row=1, column=1).font = header_font
            ws.cell(row=1, column=1).fill = header_fill

            row_num = 2
            for cat in [document.content.paragraphs, document.content.headings]:
                for item in cat:
                    if selected_set is None or item.id in selected_set:
                        ws.append([item.type, getattr(item, 'text', ''), ""])
                        row_num += 1
        else:
            if options.tables_in_separate_sheets:
                for idx, t in enumerate(selected_tables):
                    sheet_name = (t.title or f"Table {idx+1}")[:31]  # Excel sheet title max 31 chars
                    sheet_name = sheet_name.replace(":", "").replace("/", "").replace("\\", "").replace("?", "").replace("*", "").replace("[", "").replace("]", "")
                    ws = wb.create_sheet(title=sheet_name or f"Table_{idx+1}")

                    start_row = 1
                    if t.title:
                        ws.cell(row=start_row, column=1, value=t.title).font = Font(name="Calibri", size=14, bold=True, color="0F172A")
                        start_row += 2

                    if t.headers:
                        for col_idx, h in enumerate(t.headers, start=1):
                            cell = ws.cell(row=start_row, column=col_idx, value=h)
                            cell.fill = header_fill
                            cell.font = header_font
                            cell.border = thin_border
                        start_row += 1

                    for r_data in t.data:
                        for col_idx, val in enumerate(r_data, start=1):
                            cell = ws.cell(row=start_row, column=col_idx, value=val)
                            cell.font = cell_font
                            cell.border = thin_border
                        start_row += 1

                    # Auto-fit column widths
                    for col in ws.columns:
                        max_len = max(len(str(cell.value or '')) for cell in col)
                        col_letter = get_column_letter(col[0].column)
                        ws.column_dimensions[col_letter].width = max(max_len + 4, 12)

            else:
                ws = wb.create_sheet(title="Tables")
                curr_row = 1
                for idx, t in enumerate(selected_tables):
                    if t.title:
                        ws.cell(row=curr_row, column=1, value=t.title).font = Font(name="Calibri", size=13, bold=True)
                        curr_row += 1

                    if t.headers:
                        for col_idx, h in enumerate(t.headers, start=1):
                            cell = ws.cell(row=curr_row, column=col_idx, value=h)
                            cell.fill = header_fill
                            cell.font = header_font
                            cell.border = thin_border
                        curr_row += 1

                    for r_data in t.data:
                        for col_idx, val in enumerate(r_data, start=1):
                            cell = ws.cell(row=curr_row, column=col_idx, value=val)
                            cell.font = cell_font
                            cell.border = thin_border
                        curr_row += 1

                    curr_row += 2  # spacing between tables

        if "Sheet" in wb.sheetnames:
            wb.remove(default_sheet)

        wb.save(str(output_path))
        return output_path
