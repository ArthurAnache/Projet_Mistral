from pydantic import BaseModel
from datetime import datetime
from typing import List, Dict, Any, Optional

class AnalyzeRequest(BaseModel):
    keyword: str
    sentiment_filter: Optional[str] = "all"

class SearchHistoryResponse(BaseModel):
    id: int
    keyword: str
    summary: str
    sources: Optional[List[Dict[str, Any]]] = []  # <-- NOUVEL CHAMP ICI
    created_at: datetime

    class Config:
        from_attributes = True