import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    // In dev, /api is forwarded to the Django server so no CORS setup is needed.
    proxy: { '/api': 'http://127.0.0.1:8000' },
  },
})
