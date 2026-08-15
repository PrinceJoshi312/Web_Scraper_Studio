from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class ExportOptions(BaseModel):
    # PDF options
    page_size: str = "A4"  # "A4", "Letter"
    orientation: str = "portrait"  # "portrait", "landscape"
    margins: str = "normal"  # "normal", "narrow", "wide"
    include_page_numbers: bool = True
    include_source_url: bool = True
    include_extraction_date: bool = True
    include_toc: bool = False
    repeat_table_headers: bool = True
    preserve_headings: bool = True

    # Table clean options
    clean_whitespace: bool = True
    remove_empty_rows: bool = True
    remove_empty_columns: bool = True
    preserve_headers: bool = True

    # XLSX / Multi-table options
    tables_in_separate_sheets: bool = True

    # File naming
    filename: Optional[str] = None


class ExportRequest(BaseModel):
    session_id: str
    selected_ids: List[str] = Field(default_factory=list)
    export_format: str  # pdf, docx, xlsx, csv, json, markdown, txt, html, zip
    options: ExportOptions = Field(default_factory=ExportOptions)


class ExportJob(BaseModel):
    job_id: str
    session_id: str
    status: str  # "QUEUED", "PROCESSING", "COMPLETED", "FAILED"
    export_format: str
    filename: str
    download_url: Optional[str] = None
    file_size_bytes: Optional[int] = None
    error_message: Optional[str] = None
    created_at: str
    completed_at: Optional[str] = None
