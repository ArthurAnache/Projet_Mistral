import os
import httpx
from fastapi import HTTPException

async def generate_synthesis(keyword: str, articles: list, sentiment_filter: str = "all") -> str:
    api_key = os.getenv("MISTRAL_API_KEY")
    
    # On prepare le contexte avec les titres et descriptions des news
    context = "\n".join([f"- {a['title']}: {a['description']}" for a in articles])
    
    # Ajout du filtre de sentiment dans le prompt
    filter_instruction = ""
    if sentiment_filter == "positive_only":
        filter_instruction = "\nFILTRE STRICT : Tu dois absolument exclure toute information négative ou neutre. Les 3 parties de ta synthèse doivent être UNIQUEMENT Positives, en utilisant UNIQUEMENT la balise [POSITIF]. Si les articles ne contiennent aucune information positive, réponds EXACTEMENT par la phrase : 'Aucune actualité positive n'a été trouvée sur ce sujet.' et ne génère aucune partie."
    elif sentiment_filter == "positive_neutral":
        filter_instruction = "\nFILTRE STRICT : Tu dois absolument exclure toute information négative. Les 3 parties de ta synthèse doivent être UNIQUEMENT Positives ou Neutres, en utilisant UNIQUEMENT les balises [POSITIF] ou [NEUTRE]. Si les articles ne contiennent aucune information positive ou neutre, réponds EXACTEMENT par la phrase : 'Aucune actualité positive ou neutre n'a été trouvée sur ce sujet.' et ne génère aucune partie."

    prompt = f"""
    Tu es un assistant de veille d'actualites. 
    Sujet : {keyword}
    Articles recents trouves :
    {context}
    
    Instructions :
    Rédige une synthèse structurée et concise de ces actualités, divisée en 3 grandes parties (ex: 1. Contexte, 2. Développements, 3. Conséquences).
    Chaque partie doit aller à l'essentiel avec un paragraphe court et 1 à 2 points clés sous forme de liste à puces. Le but est d'avoir une lecture rapide et agréable.
    Pour CHAQUE partie, tu dois analyser la tendance spécifique des informations présentées parmi CES 3 CHOIX STRICTS : Positive, Neutre ou Négative (aucun autre mot).
    {filter_instruction}
    
    FORMAT DE REPONSE ATTENDU STRICT :
    Pour chacune des 3 parties, commence obligatoirement par un titre de niveau 3 (###) contenant la balise de sentiment suivie du titre de la partie.
    Les seules balises autorisées sont [POSITIF], [NEUTRE], ou [NEGATIF] (sans accent). N'utilise jamais de balise comme [MIXTE] ou [NÉGATIF].
    Exemple exact attendu pour chaque partie :
    ### [POSITIF] Nom de la partie
    - Point clé concis 1...
    """

    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    payload = {
        "model": "mistral-small-latest",
        "messages": [{"role": "user", "content": prompt}]
    }

    # Ajout d'un timeout de 60 secondes (la synthese longue prend plus de 5s par defaut)
    async with httpx.AsyncClient(timeout=60.0) as client:
        try:
            response = await client.post("https://api.mistral.ai/v1/chat/completions", headers=headers, json=payload)
            response.raise_for_status()
            data = response.json()
            return data["choices"][0]["message"]["content"]
        except httpx.TimeoutException:
            raise Exception("L'API Mistral a mis trop de temps a repondre (Timeout).")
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