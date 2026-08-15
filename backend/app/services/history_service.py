import json
import datetime
from typing import List, Dict, Any, Optional
from pathlib import Path

from app.core.config import settings

HISTORY_FILE: Path = settings.OUTPUT_DIR / "history.json"


class HistoryService:
    @staticmethod
    def get_history() -> List[Dict[str, Any]]:
        if not HISTORY_FILE.exists():
            return []
        try:
            with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []

    @staticmethod
    def add_history(
        session_id: str,
        url: str,
        title: str,
        format_type: str,
        item_count: int,
        filename: str,
        job_id: str
    ):
        history = HistoryService.get_history()
        entry = {
            "job_id": job_id,
            "session_id": session_id,
            "url": url,
            "title": title,
            "format": format_type,
            "item_count": item_count,
            "filename": filename,
            "created_at": datetime.datetime.now().isoformat()
        }
        # Prepend entry
        history.insert(0, entry)
        # Keep latest 50 entries
        history = history[:50]

        try:
            with open(HISTORY_FILE, "w", encoding="utf-8") as f:
                json.dump(history, f, indent=2)
        except Exception:
            pass

    @staticmethod
    def delete_history_entry(job_id: str):
        history = HistoryService.get_history()
        history = [e for e in history if e.get("job_id") != job_id]
        with open(HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump(history, f, indent=2)
