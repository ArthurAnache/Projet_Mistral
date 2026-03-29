import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    // Vous pouvez mettre l'URL spécifique :
    allowedHosts: [
      'vtzfx-2a01-e0a-b27-2540-8b4-36b9-cfe4-4518.a.free.pinggy.link',
      '.pinggy.link' // Astuce : ceci autorise tous les sous-domaines Pinggy !
    ]
    
    // Alternative : mettez `allowedHosts: true` pour autoriser TOUTES les URLs 
    // (très pratique si votre URL Pinggy change à chaque fois)
  }
})
