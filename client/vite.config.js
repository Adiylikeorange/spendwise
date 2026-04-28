import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      '/add_expense': 'http://127.0.0.1:5001',
      '/analyze': 'http://127.0.0.1:5001',
      '/history': 'http://127.0.0.1:5001',
      '/predict': 'http://127.0.0.1:5001',
      '/chat': 'http://127.0.0.1:5001',
    },
  },
})
