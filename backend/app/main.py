import json
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List

from app.database import get_db
from app.models import SearchHistory
from app.schemas import AnalyzeRequest, SearchHistoryResponse
from app.services.mistral_ai import generate_synthesis

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/history", response_model=List[SearchHistoryResponse])
async def get_history(db: AsyncSession = Depends(get_db)):
    try:
        result = await db.execute(select(SearchHistory).order_by(SearchHistory.created_at.desc()))
        history = result.scalars().all()
        
        # CORRECTION : Conversion du texte brut en vraie liste Python
        for item in history:
            if isinstance(item.sources, str):
                try:
                    item.sources = json.loads(item.sources)
                except json.JSONDecodeError:
                    item.sources = []
                    
        return history
    except Exception as e:
        print(f"ERREUR GET /api/history : {str(e)}")
        raise HTTPException(status_code=500, detail="Impossible de lire l historique")

@app.post("/api/analyze")
async def analyze_topic(request: AnalyzeRequest, db: AsyncSession = Depends(get_db)):
    try:
        # 1. Recuperation des articles (Exemple de source)
        articles = [
            {
                "title": f"Recherche Google Actualites : {request.keyword}", 
                "url": f"https://news.google.com/search?q={request.keyword}", 
                "description": "Dernieres informations issues de la veille."
            }
        ]
        
        # 2. Appel a Mistral pour generer le texte
        summary_text = await generate_synthesis(request.keyword, articles)
        
        # 3. Sauvegarde dans PostgreSQL
        new_search = SearchHistory(
            keyword=request.keyword,
            summary=summary_text,
            sources=articles
        )
        db.add(new_search)
        await db.commit()
        await db.refresh(new_search)
        
        return {
            "id": new_search.id,
            "keyword": new_search.keyword,
            "summary": new_search.summary,
            "sources": new_search.sources,
            "created_at": new_search.created_at
        }
        
    except Exception as e:
        print(f"ERREUR POST /api/analyze : {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))