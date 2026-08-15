from fastapi import APIRouter, HTTPException, status
from fastapi.responses import FileResponse
from app.services.export_service import ExportService

router = APIRouter()


@router.get("/download/{job_id}")
def download_file(job_id: str):
    job = ExportService.get_job(job_id)
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Export job not found.")

    file_path = ExportService.get_job_file_path(job_id)
    if not file_path or not file_path.exists():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="File not found or expired.")

    return FileResponse(
        path=file_path,
        filename=job.filename,
        media_type="application/octet-stream"
    )
