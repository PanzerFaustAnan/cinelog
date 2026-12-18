import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

export default defineConfig({
  plugins: [react()],
  server: {
    // While developing, the page runs on port 5173 and the API on 8000.
    // Vite forwards every request that starts with /api to the API, so the
    // browser only ever talks to one address and the page can simply call
    // fetch('/api/...') without knowing the API's port.
    proxy: {
      '/api': 'http://localhost:8000',
    },
  },
})
