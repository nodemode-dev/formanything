import { defineConfig } from 'vite';

const WINDOW_PORT = 6269;
const PREVIEW_PORT = 6270;
const ENGINE_PORT = Number(process.env.FORMANYTHING_PORT) || 8269;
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
    fs: { allow: ['.', '../kit/CONTRACT.md'] },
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
