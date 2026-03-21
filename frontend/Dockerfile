# frontend/Dockerfile

# ETAPE 1 : Build de l'application React avec Node.js
FROM node:24-alpine as build
WORKDIR /app

# On copie d'abord les fichiers de configuration pour installer les dependances
COPY package*.json ./
RUN npm install

# On copie le reste du code et on lance la compilation (Vite)
COPY . .
RUN npm run build

# ETAPE 2 : Serveur Web de production
FROM nginx:alpine
# On copie les fichiers compiles depuis l'etape 1 vers le dossier public de Nginx
COPY --from=build /app/dist /usr/share/nginx/html
# On copie la configuration Nginx personnalisée
COPY nginx.conf /etc/nginx/conf.d/default.conf

# On expose le port 80 (port web standard)
EXPOSE 80

# Demarrage de Nginx
CMD ["nginx", "-g", "daemon off;"]