import os
import httpx
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv
from typing import Optional

load_dotenv()

async def fetch_real_news(keyword: str, period: str = "30d", language: Optional[str] = None) -> list:
    api_key = os.getenv("NEWS_API_KEY")
    
    # Lien de secours si la cle n'est pas trouvee
    fallback_link = [{
        "title": f"Recherche Google Actualites : {keyword}", 
        "url": f"https://news.google.com/search?q={keyword}", 
        "description": "Lien generique de secours."
    }]

    if not api_key:
        print("AVERTISSEMENT : NEWS_API_KEY est manquante dans le .env")
        return fallback_link

    # Calcul de la date limite en fonction de la periode demandee
    now = datetime.now(timezone.utc)
    if period == "48h":
        from_date = (now - timedelta(days=2)).strftime("%Y-%m-%dT%H:%M:%S")
    elif period == "7d":
        from_date = (now - timedelta(days=7)).strftime("%Y-%m-%d")
    else:
        # Sécurité : le plan gratuit limite à 1 mois, on utilise 28 jours pour éviter les rejets
        from_date = (now - timedelta(days=28)).strftime("%Y-%m-%d")

    # On laisse httpx encoder l'URL proprement (gère les espaces et caractères spéciaux)
    params = {
        "q": f'"{keyword}"',  # Guillemets pour forcer la correspondance exacte
        "from": from_date,
        "sortBy": "relevancy",  # Tri par pertinence plutôt que par nouveauté pure
        "pageSize": 10, # On augmente la récolte pour avoir une dizaine d'articles
        "apiKey": api_key
    }
    if language:
        params["language"] = language
    
    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            response = await client.get("https://newsapi.org/v2/everything", params=params)
            
            if response.status_code == 200:
                data = response.json()
                raw_articles = data.get("articles", [])
                
                valid_articles = []
                for item in raw_articles:
                    title = item.get("title")
                    # On evite les articles supprimes par NewsAPI
                    if title and title != "[Removed]":
                        valid_articles.append({
                            "title": title,
                            "url": item.get("url"),
                            "description": item.get("description", "Pas de description")
                        })
                
                # Si aucun article n'est trouve, on renvoie le lien Google
                if not valid_articles:
                    return fallback_link
                    
                return valid_articles
            else:
                print(f"ERREUR NewsAPI (Code {response.status_code}) : {response.text}")
                return fallback_link
                
        except Exception as e:
            print(f"ERREUR CRITIQUE NewsAPI : {str(e)}")
            return fallback_link