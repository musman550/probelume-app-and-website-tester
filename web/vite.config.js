import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import { viteSingleFile } from 'vite-plugin-singlefile';
export default defineConfig(({ mode }) => ({
  plugins: [react(), ...(mode === 'single' ? [viteSingleFile()] : [])],
  build: mode === 'single' ? { outDir: 'dist-single', copyPublicDir: false, assetsInlineLimit: 100000000 } : {},
  server: { proxy: { '/api': { target: 'http://localhost:8000', changeOrigin: true } } },
}));
