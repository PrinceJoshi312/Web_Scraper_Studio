from typing import List, Optional
from pydantic import BaseModel, Field


class SelectionItem(BaseModel):
    id: str
    type: str
    title: Optional[str] = None


class SelectionBasket(BaseModel):
    session_id: str
    selected_ids: List[str] = Field(default_factory=list)
    preset: Optional[str] = None  # e.g. "all", "main_content", "tables", "media", "files"


class SmartSelectionRequest(BaseModel):
    session_id: str
    preset: str  # "everything", "main_content", "tables_only", "media_only", "files_only", "no_noise"
