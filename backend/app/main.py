import json
import traceback
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import delete
from typing import List

from app.database import get_db
from app.models import SearchHistory
from app.schemas import AnalyzeRequest, SearchHistoryResponse
from app.services.mistral_ai import generate_synthesis
from app.services.news_api import fetch_real_news  # Import du vrai moteur de recherche

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/history", response_model=List[SearchHistoryResponse])
async def get_history(limit: int = 20, offset: int = 0, db: AsyncSession = Depends(get_db)):
    try:
        result = await db.execute(select(SearchHistory).order_by(SearchHistory.created_at.desc()).limit(limit).offset(offset))
        history = result.scalars().all()
        
        # On reconstruit une liste de dictionnaires propre pour FastAPI
        clean_history = []
        for item in history:
            # On recupere les sources et on s'assure que c'est une liste
            sources_list = item.sources
            
            # Nettoyage robuste : boucle pour corriger les historiques doublement encodes
            while isinstance(sources_list, str):
                try:
                    sources_list = json.loads(sources_list)
                except Exception:
                    break
                    
            if not isinstance(sources_list, list):
                sources_list = []

            # On assemble le tout proprement
            clean_history.append({
                "id": item.id,
                "keyword": item.keyword,
                "summary": item.summary,
                "sources": sources_list,
                "created_at": item.created_at
            })
            
        return clean_history
    except Exception as e:
        print(f"ERREUR GET /api/history : {str(e)}")
        raise HTTPException(status_code=500, detail="Impossible de lire l historique")

@app.post("/api/analyze")
async def analyze_topic(request: AnalyzeRequest, db: AsyncSession = Depends(get_db)):
    try:
        # 1. Recuperation des articles en filtrant par la langue choisie par l'utilisateur.
        articles = await fetch_real_news(request.keyword, period=request.period, language=request.language)
        
        # 2. On recupere le filtre (par defaut "all" si non fourni)
        sentiment_filter = getattr(request, "sentiment_filter", "all")
        
        # 3. Appel a Mistral pour generer la synthese et extraire les sources pertinentes
        synthesis_result = await generate_synthesis(request.keyword, articles, sentiment_filter, request.language)
        summary_text = synthesis_result.get("summary", "")
        curated_sources = synthesis_result.get("sources", [])
        
        # 4. Sauvegarde dans PostgreSQL avec les sources ciblées par l'IA
        new_search = SearchHistory(
            keyword=request.keyword,
            summary=summary_text,
            sources=curated_sources
        )
        db.add(new_search)
        await db.commit()
        await db.refresh(new_search)
        
        # 5. On s'assure que le retour au Frontend est aussi une vraie liste
        # new_search.sources contient maintenant la liste organisée par l'IA
        final_sources = new_search.sources
        
        while isinstance(final_sources, str):
            try:
                final_sources = json.loads(final_sources)
            except Exception:
                break
                
        if not isinstance(final_sources, list):
            final_sources = []
                
        return {
            "id": new_search.id,
            "keyword": new_search.keyword,
            "summary": new_search.summary,
            "sources": final_sources,
            "created_at": new_search.created_at
        }
        
    except Exception as e:
        error_msg = str(e) or repr(e)
        print(f"ERREUR POST /api/analyze : {error_msg}")
        traceback.print_exc() # Affiche le bloc rouge d'erreur complet dans votre terminal
        raise HTTPException(status_code=500, detail=error_msg)

@app.delete("/api/history/{item_id}")
async def delete_history_item(item_id: int, db: AsyncSession = Depends(get_db)):
    try:
        result = await db.execute(select(SearchHistory).where(SearchHistory.id == item_id))
        item = result.scalar_one_or_none()
        if not item:
            raise HTTPException(status_code=404, detail="Recherche non trouvee")
        
        await db.delete(item)
        await db.commit()
        return {"message": "Recherche supprimee avec succes"}
    except Exception as e:
        print(f"ERREUR DELETE /api/history/{item_id} : {str(e)}")
        raise HTTPException(status_code=500, detail="Impossible de supprimer la recherche")

@app.delete("/api/history")
async def clear_history(db: AsyncSession = Depends(get_db)):
    try:
        await db.execute(delete(SearchHistory))
        await db.commit()
        return {"message": "Historique vide avec succes"}
    except Exception as e:
        print(f"ERREUR DELETE /api/history : {str(e)}")
        raise HTTPException(status_code=500, detail="Impossible de vider l historique")