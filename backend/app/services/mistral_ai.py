import os
import httpx
import re
from fastapi import HTTPException

async def translate_to_french(keyword: str) -> str:
    api_key = os.getenv("MISTRAL_API_KEY")
    if not api_key:
        return keyword
    
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    prompt = f"Traduis ce mot-clé ou cette courte phrase en français pour une recherche d'actualités. Ne réponds QUE par la traduction, sans aucun guillemet, point ou explication :\n{keyword}"
    payload = {
        "model": "mistral-small-latest",
        "messages": [{"role": "user", "content": prompt}]
    }
    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            response = await client.post("https://api.mistral.ai/v1/chat/completions", headers=headers, json=payload)
            response.raise_for_status()
            return response.json()["choices"][0]["message"]["content"].strip()
        except:
            return keyword

async def translate_synthesis(text: str, target_language: str) -> str:
    lang_map = {"fr": "Français", "en": "Anglais", "es": "Espagnol", "de": "Allemand", "pt": "Portugais", "ru": "Russe", "zh": "Chinois", "ja": "Japonais"}
    target_lang = lang_map.get(target_language, "Français")
    
    api_key = os.getenv("MISTRAL_API_KEY")
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    prompt = f"Traduis le texte d'analyse suivant en {target_lang}. Conserve ABSOLUMENT toute la mise en forme Markdown. IMPORTANT : Laisse les balises [POSITIF], [NEUTRE] et [NEGATIF] exactement telles quelles en français (ne les traduis surtout pas). Ne rajoute aucune introduction ni conclusion.\n\nTexte à traduire :\n{text}"
    payload = {
        "model": "mistral-small-latest",
        "messages": [{"role": "user", "content": prompt}]
    }
    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.post("https://api.mistral.ai/v1/chat/completions", headers=headers, json=payload)
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"].strip()

async def generate_synthesis(keyword: str, articles: list, sentiment_filter: str = "all", language: str = "fr") -> dict:
    api_key = os.getenv("MISTRAL_API_KEY")
    
    # On prepare le contexte avec les titres, descriptions et URL des news
    context = "\n\n".join([f"Article Source:\n- Titre: {a.get('title', 'N/A')}\n- Description: {a.get('description', 'N/A')}\n- URL: {a.get('url', 'N/A')}" for a in articles])
    
    # Traduction du code de langue pour les consignes de l'IA
    lang_map = {"fr": "Français", "en": "Anglais", "es": "Espagnol", "de": "Allemand", "pt": "Portugais", "ru": "Russe", "zh": "Chinois", "ja": "Japonais"}
    target_lang = lang_map.get(language, "Français")
    
    # Anti-hallucination : Si aucun vrai article n'est trouve (lien de secours uniquement)
    if len(articles) == 1 and "Lien generique de secours" in articles[0].get("description", ""):
        summary = f"Aucune actualité pertinente n'a pu être trouvée via NewsAPI pour le mot-clé **'{keyword}'** avec la langue **{target_lang}**. \n\n*Astuce : Si vous cherchez des articles dans une autre langue, veillez à traduire votre mot-clé dans la barre de recherche (ex: 'European Union' ou 'Unión Europea' au lieu de 'Union Européenne').*"
        return {"summary": summary, "sources": articles}

    # Ajout du filtre de sentiment dans le prompt
    filter_instruction = ""
    if sentiment_filter == "positive_only":
        filter_instruction = "\nFILTRE STRICT : Tu dois absolument exclure toute information négative ou neutre. Les parties de ta synthèse doivent être UNIQUEMENT Positives, en utilisant UNIQUEMENT la balise [POSITIF]. Si les articles pertinents ne contiennent aucune information positive, réponds EXACTEMENT par la phrase : 'Aucune actualité positive n'a été trouvée sur ce sujet.' et ne génère aucune partie."
    elif sentiment_filter == "positive_neutral":
        filter_instruction = "\nFILTRE STRICT : Tu dois absolument exclure toute information négative. Les parties de ta synthèse doivent être UNIQUEMENT Positives ou Neutres, en utilisant UNIQUEMENT les balises [POSITIF] ou [NEUTRE]. Si les articles pertinents ne contiennent aucune information positive ou neutre, réponds EXACTEMENT par la phrase : 'Aucune actualité positive ou neutre n'a été trouvée sur ce sujet.' et ne génère aucune partie."

    prompt = f"""
    Tu es un analyste expert en veille d'actualités. 
    Sujet PRINCIPAL : {keyword}
    Articles recents trouves :
    {context}
    
    Instructions :
    Rédige l'intégralité de ton analyse et de ta réponse en {target_lang}.
    Oublie les structures génériques de type "Contexte/Développements/Conséquences". 
    Lis attentivement les articles fournis et IGNORE TOTALEMENT tous ceux qui n'ont aucun rapport direct avec le Sujet PRINCIPAL ("{keyword}").
    À partir des seuls articles pertinents, dégage entre 1 et 3 thématiques distinctes liées au sujet.
    Pour chaque thématique pertinente, rédige une analyse détaillée en incluant des faits précis, des chiffres ou des événements concrets tirés UNIQUEMENT des sources fournies qui traitent de ce sujet.
    Formate chaque analyse avec une courte introduction factuelle et une liste à puces contenant les détails spécifiques.
    N'ajoute AUCUNE conclusion, ni résumé global, ni liste de sources supplémentaire à la fin de ta réponse. Ne génère la balise [SOURCE_URL:...] qu'une seule fois par thématique.
    Pour CHAQUE thématique, tu dois analyser la tendance spécifique des informations présentées parmi CES 3 CHOIX STRICTS : Positive, Neutre ou Négative (aucun autre mot).
    {filter_instruction}
    
    FORMAT DE REPONSE ATTENDU STRICT :
    Pour chacune des thématiques, commence obligatoirement par un titre de niveau 3 (###) contenant la balise de sentiment suivie du titre précis de la thématique abordée.
    ATTENTION : Tu dois IMPERATIVEMENT conserver les balises de sentiment exactes en français : [POSITIF], [NEUTRE], ou [NEGATIF]. Ne les traduis PAS, même si tu rédiges en {target_lang}. L'utilisation des 3 croisillons (###) au début de chaque titre est OBLIGATOIRE.
    À la toute fin de la description de CHAQUE thématique, tu dois ajouter une balise spéciale contenant l'URL de l'article source principal que tu as utilisé. La balise doit être EXACTEMENT au format : [SOURCE_URL:http://www.example.com/article]
    Exemple exact attendu pour chaque thématique :
    ### [POSITIF] Titre précis de la thématique (ex: Lancement du produit X en Europe)
    - Détail factuel et précis 1...
    - Détail factuel et précis 2...
    [SOURCE_URL:http://www.source-principale.com/article-xyz]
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
            
            raw_summary = response.json()["choices"][0]["message"]["content"]

            # 1. Extraire les URLs des sources citées par l'IA dans l'ordre
            source_urls = re.findall(r'\[SOURCE_URL:(.*?)\]', raw_summary)

            # 2. Nettoyer le texte de la synthèse pour retirer les balises d'URL
            clean_summary = re.sub(r'\s*\[SOURCE_URL:.*?\]\s*', '', raw_summary).strip()

            # 3. Construire la liste des sources ordonnée, en se basant sur les URLs extraites
            curated_sources = []
            seen_urls = set()
            articles_by_url = {article['url']: article for article in articles if 'url' in article}
            
            for url in source_urls:
                if url in articles_by_url and url not in seen_urls:
                    curated_sources.append(articles_by_url[url])
                    seen_urls.add(url)
            
            return {"summary": clean_summary, "sources": curated_sources}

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