from sqlalchemy import Column, Integer, String, Text, DateTime, JSON
from datetime import datetime
from app.database import Base

class SearchHistory(Base):
    __tablename__ = "search_history"

    id = Column(Integer, primary_key=True, index=True)
    keyword = Column(String, index=True, nullable=False)
    summary = Column(Text, nullable=False)
    sources = Column(JSON, default=list)  # <-- NOUVELLE COLONNE ICI
    created_at = Column(DateTime, default=datetime.utcnow)