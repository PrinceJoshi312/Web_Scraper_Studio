from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, HttpUrl

from app.services.analysis_service import AnalysisService
from app.services.selection_service import SelectionService
from app.models.content import NormalizedDocument
from app.models.selection import SmartSelectionRequest
from app.fetch.base import URLValidationError, FetchError

router = APIRouter()


class AnalyzeRequest(BaseModel):
    url: str
    force_browser: bool = False


@router.post("/analyze", response_model=NormalizedDocument)
def analyze_page(request: AnalyzeRequest):
    try:
        doc = AnalysisService.analyze_url(request.url, force_browser=request.force_browser)
        return doc
    except URLValidationError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid URL: {str(e)}"
        )
    except FetchError as e:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Failed to fetch content from URL: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An unexpected error occurred during analysis: {str(e)}"
        )


@router.post("/analyze/preset")
def select_preset(request: SmartSelectionRequest):
    doc = AnalysisService.get_document(request.session_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Active document session not found or expired.")

    selected_ids = SelectionService.apply_preset(doc, request.preset)
    return {
        "session_id": request.session_id,
        "preset": request.preset,
        "selected_ids": selected_ids,
        "count": len(selected_ids)
    }
