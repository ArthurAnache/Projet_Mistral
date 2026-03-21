# backend/Dockerfile

# Utilisation d'une image Python legere et officielle
FROM python:3.12-slim

# Definition du repertoire de travail dans le conteneur
WORKDIR /app

# Installation des dependances systeme necessaires pour compiler certains paquets (comme psycopg2)
RUN apt-get update && apt-get install -y gcc libpq-dev && rm -rf /var/lib/apt/lists/*

# Copie du fichier des dependances et installation
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copie de tout le reste du code source
COPY . .

# Commande pour demarrer le serveur Uvicorn sur le port 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]