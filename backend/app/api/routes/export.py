from fastapi import APIRouter, HTTPException, status
from app.services.analysis_service import AnalysisService
from app.services.export_service import ExportService
from app.models.export import ExportRequest, ExportJob

router = APIRouter()


@router.post("/export", response_model=ExportJob)
def create_export(request: ExportRequest):
    doc = AnalysisService.get_document(request.session_id)
    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session expired or document not found. Please analyze the URL again."
        )

    try:
        job = ExportService.create_export_job(doc, request)
        if job.status == "FAILED":
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Export generation failed: {job.error_message}"
            )
        return job
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.get("/export/{job_id}", response_model=ExportJob)
def get_export_status(job_id: str):
    job = ExportService.get_job(job_id)
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Export job not found.")
    return job
