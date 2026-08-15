import uuid
import datetime
from pathlib import Path
from typing import Dict, Optional

from app.core.config import settings
from app.models.content import NormalizedDocument
from app.models.export import ExportRequest, ExportJob, ExportOptions
from app.exporters.pdf import PDFExporter
from app.exporters.docx import DOCXExporter
from app.exporters.xlsx import XLSXExporter
from app.exporters.csv import CSVExporter
from app.exporters.json import JSONExporter
from app.exporters.markdown import MarkdownExporter
from app.exporters.text import TextExporter
from app.exporters.html import HTMLExporter
from app.exporters.zip import ZIPExporter
from app.services.history_service import HistoryService
from app.core.logging import logger

JOBS_CACHE: Dict[str, ExportJob] = {}

EXPORTERS_MAP = {
    "pdf": PDFExporter(),
    "docx": DOCXExporter(),
    "xlsx": XLSXExporter(),
    "csv": CSVExporter(),
    "json": JSONExporter(),
    "markdown": MarkdownExporter(),
    "txt": TextExporter(),
    "html": HTMLExporter(),
    "zip": ZIPExporter(),
}


class ExportService:
    @staticmethod
    def create_export_job(document: NormalizedDocument, request: ExportRequest) -> ExportJob:
        job_id = f"job_{uuid.uuid4().hex[:10]}"
        fmt = request.export_format.lower()

        if fmt not in EXPORTERS_MAP:
            raise ValueError(f"Unsupported export format '{fmt}'. Supported formats: {list(EXPORTERS_MAP.keys())}")

        ext = "md" if fmt == "markdown" else fmt
        filename = request.options.filename or f"extracted_content_{document.session_id[:8]}.{ext}"
        if not filename.endswith(f".{ext}"):
            filename = f"{filename}.{ext}"

        job = ExportJob(
            job_id=job_id,
            session_id=request.session_id,
            status="QUEUED",
            export_format=fmt,
            filename=filename,
            created_at=datetime.datetime.now().isoformat()
        )
        JOBS_CACHE[job_id] = job

        # Execute export
        try:
            job.status = "PROCESSING"
            exporter = EXPORTERS_MAP[fmt]
            output_file = settings.OUTPUT_DIR / f"{job_id}_{filename}"

            logger.info(f"Starting export job {job_id} for format '{fmt}' to {output_file}")
            exporter.export(document, request.selected_ids, request.options, output_file)

            job.status = "COMPLETED"
            job.download_url = f"/api/download/{job_id}"
            job.file_size_bytes = output_file.stat().st_size if output_file.exists() else 0
            job.completed_at = datetime.datetime.now().isoformat()

            # Record history
            HistoryService.add_history(
                session_id=document.session_id,
                url=document.page.url,
                title=document.page.title,
                format_type=fmt,
                item_count=len(request.selected_ids) if request.selected_ids else document.statistics.total_elements,
                filename=filename,
                job_id=job_id
            )

        except Exception as e:
            logger.error(f"Export job {job_id} failed: {str(e)}", exc_info=True)
            job.status = "FAILED"
            job.error_message = str(e)

        return job

    @staticmethod
    def get_job(job_id: str) -> Optional[ExportJob]:
        return JOBS_CACHE.get(job_id)

    @staticmethod
    def get_job_file_path(job_id: str) -> Optional[Path]:
        job = JOBS_CACHE.get(job_id)
        if not job or job.status != "COMPLETED":
            return None
        file_path = settings.OUTPUT_DIR / f"{job_id}_{job.filename}"
        return file_path if file_path.exists() else None
