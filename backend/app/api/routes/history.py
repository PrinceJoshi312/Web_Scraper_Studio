from fastapi import APIRouter
from app.services.history_service import HistoryService

router = APIRouter()


@router.get("/history")
def get_history():
    return HistoryService.get_history()


@router.delete("/history/{job_id}")
def delete_history_item(job_id: str):
    HistoryService.delete_history_entry(job_id)
    return {"status": "deleted", "job_id": job_id}
