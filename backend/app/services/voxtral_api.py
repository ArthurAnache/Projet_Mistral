import os
import httpx
from fastapi import HTTPException

async def transcribe_audio(audio_bytes: bytes, filename: str) -> str:
    api_key = os.getenv("MISTRAL_API_KEY")
    if not api_key:
        raise HTTPException(status_code=500, detail="Cle API Mistral introuvable.")

    headers = {"Authorization": f"Bearer {api_key}"}

    # On envoie le fichier tel quel (webm)
    files = {
        "file": (filename, audio_bytes, "audio/webm")
    }
    
    # LE VRAI NOM DU MODELE AUDIO DE MISTRAL
    data = {"model": "voxtral-mini-latest"}

    async with httpx.AsyncClient() as client:
        response = await client.post(
            "https://api.mistral.ai/v1/audio/transcriptions",
            headers=headers,
            files=files,
            data=data,
            timeout=30.0
        )
        
        if response.status_code != 200:
            print(f"Erreur Mistral: {response.text}")
            raise HTTPException(status_code=502, detail="Erreur lors de la transcription.")
            
        result = response.json()
        return result.get("text", "")