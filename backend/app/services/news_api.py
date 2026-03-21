import os
import httpx
from dotenv import load_dotenv

load_dotenv()

async def fetch_real_news(keyword: str) -> list:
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

    # On demande a NewsAPI les articles les plus pertinents en francais
    url = f"https://newsapi.org/v2/everything?q={keyword}&language=fr&sortBy=relevancy&pageSize=5&apiKey={api_key}"
    
    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            response = await client.get(url)
            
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