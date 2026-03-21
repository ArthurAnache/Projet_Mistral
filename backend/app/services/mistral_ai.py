import os
import httpx
from fastapi import HTTPException

async def generate_synthesis(keyword: str, articles: list) -> str:
    api_key = os.getenv("MISTRAL_API_KEY")
    
    # On prepare le contexte avec les titres et descriptions des news
    context = "\n".join([f"- {a['title']}: {a['description']}" for a in articles])
    
    prompt = f"""
    Tu es un assistant de veille d'actualites. 
    Sujet : {keyword}
    Articles recents trouves :
    {context}
    
    Rédige une synthèse de ces actualités en 3 points clés. 
    Sois factuel et base-toi uniquement sur les informations fournies.
    """

    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    payload = {
        "model": "mistral-small-latest",
        "messages": [{"role": "user", "content": prompt}]
    }

    async with httpx.AsyncClient() as client:
        response = await client.post("https://api.mistral.ai/v1/chat/completions", headers=headers, json=payload)
        data = response.json()
        return data["choices"][0]["message"]["content"]
'''
import os
import httpx
import json
from fastapi import HTTPException

async def generate_synthesis(keyword: str, articles: list) -> str:
    # 1. Recuperation de la cle API
    api_key = os.getenv("MISTRAL_API_KEY")
    
    if not api_key:
        print("ERREUR : MISTRAL_API_KEY est manquante dans les variables d environnement")
        raise HTTPException(status_code=500, detail="MISTRAL_API_KEY not configured")
    
    # 2. Preparation du contexte (titres et descriptions des articles)
    if not articles:
        return "Aucune actualite recente n a ete trouvee pour ce sujet."

    context = "\n".join([f"- {a.get('title', 'Sans titre')}: {a.get('description', 'Pas de description')}" for a in articles])
    
    # 3. Construction du prompt pour un modele performant
    prompt = f"""
    Tu es un expert en analyse d actualites de haute precision.
    Sujet de veille : {keyword}
    
    Articles sources :
    {context}
    
    Instructions :
    Redige une synthese structuree et analytique de ces actualites en 3 points cles. 
    Utilise un ton professionnel. Base-toi exclusivement sur les sources fournies.
    Formate le resultat en Markdown.
    """

    # 4. Configuration de la requete
    # Note : On utilise mistral-large-latest pour une performance maximale
    headers = {
        "Authorization": f"Bearer {api_key}", 
        "Content-Type": "application/json",
        "Accept": "application/json"
    }
    
    payload = {
        "model": "mistral-large-latest",
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.7
    }

    # 5. Appel a l API avec gestion d erreurs poussee
    async with httpx.AsyncClient(timeout=60.0) as client:
        try:
            response = await client.post(
                "https://api.mistral.ai/v1/chat/completions", 
                headers=headers, 
                json=payload
            )
            
            # Si l API renvoie une erreur (401, 404, 429, 500, etc.)
            if response.status_code != 200:
                error_detail = response.text
                print(f"ERREUR API MISTRAL (Code {response.status_code}) : {error_detail}")
                
                # Message specifique pour le modele Large (souvent lie au paiement)
                if response.status_code == 402 or "model_not_found" in error_detail:
                    raise HTTPException(
                        status_code=402, 
                        detail="Le modele Mistral Large necessite un compte avec facturation activee."
                    )
                
                raise HTTPException(
                    status_code=response.status_code,
                    detail=f"Erreur Mistral : {error_detail}"
                )

            data = response.json()
            
            # 6. Verification de la structure de reponse
            if "choices" not in data or not data["choices"]:
                print(f"STRUCTURE DE REPONSE API INVALIDE : {data}")
                raise HTTPException(
                    status_code=500,
                    detail="Format de reponse inattendu de la part de Mistral"
                )
            
            return data["choices"][0]["message"]["content"]

        except httpx.TimeoutException:
            print("ERREUR : Le modele Mistral Large a mis trop de temps a repondre (Timeout)")
            raise HTTPException(status_code=504, detail="Mistral API timeout")
        except Exception as e:
            print(f"ERREUR CRITIQUE DANS generate_synthesis : {str(e)}")
            raise HTTPException(status_code=500, detail=str(e))
'''