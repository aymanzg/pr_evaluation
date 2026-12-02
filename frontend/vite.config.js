import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],
  base: '/assets/pr_evaluation/frontend/',
  build: {
    outDir: '../pr_evaluation/public/frontend',
    emptyOutDir: true,
    target: 'es2019',
    chunkSizeWarningLimit: 1200,
  },
  server: {
    port: 8092,
    proxy: {
      '^/(api|assets|files|login|app|printview)': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: false,
        headers: { Host: 'pr.local' },
      },
    },
  },
})
