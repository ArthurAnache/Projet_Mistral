import os
import asyncio
import httpx
from dotenv import load_dotenv

load_dotenv()

async def test_api_direct():
    api_key = os.getenv("MISTRAL_API_KEY")
    if not api_key:
        print("Erreur: Cle API introuvable dans le fichier .env")
        return

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    print("Tentative de connexion directe a l'API Mistral...")
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(
                "https://api.mistral.ai/v1/models", 
                headers=headers
            )
            
            if response.status_code == 200:
                print("Connexion REUSSIE via HTTP !")
                data = response.json()
                models = [m["id"] for m in data.get("data", [])][:3]
                print("Modeles accessibles :", models, "...")
            else:
                print(f"Erreur HTTP {response.status_code}: {response.text}")
                
        except Exception as e:
            print(f"Erreur de connexion : {e}")

if __name__ == "__main__":
    asyncio.run(test_api_direct())