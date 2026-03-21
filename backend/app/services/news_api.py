import os
import httpx
from fastapi import HTTPException
from dotenv import load_dotenv

load_dotenv()

async def fetch_news(keyword: str):
    api_key = os.getenv("NEWS_API_KEY")
    if not api_key:
        raise HTTPException(status_code=500, detail="Cle NewsAPI manquante.")

    url = "https://newsapi.org/v2/everything"
    params = {
        "q": keyword,
        "sortBy": "publishedAt",
        "language": "fr",
        "pageSize": 5, # On prend les 5 plus récents
        "apiKey": api_key
    }

    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            
            articles = data.get("articles", [])
            return [
                {"title": a["title"], "url": a["url"], "description": a["description"]}
                for a in articles if a["title"] and a["url"]
            ]
        except Exception as e:
            print(f"Erreur NewsAPI : {e}")
            return []