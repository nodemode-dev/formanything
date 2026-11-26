import { defineConfig } from 'vite';

const WINDOW_PORT = 5650;
const PREVIEW_PORT = 5651;
const ENGINE_PORT = Number(process.env.FORMANYTHING_ENGINE_PORT) || 8650;
const proxy = {
  '/api': { target: `http://127.0.0.1:${ENGINE_PORT}`, changeOrigin: true, ws: true },
};

export default defineConfig({
  root: '.',
  publicDir: 'public',
  base: '/',
  server: {
    port: WINDOW_PORT,
    host: false,
    strictPort: true,
    proxy,
  },
  preview: {
    port: PREVIEW_PORT,
    host: false,
    strictPort: true,
    proxy,
  },
  build: {
    outDir: 'dist',
    target: 'es2022',
    sourcemap: true,
  },
});
