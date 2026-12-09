import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { defineConfig, type Plugin } from 'vite';

const FRONTEND_PORT = 6280;
const BACKEND_PORT = Number(process.env.FORMSTARTER_PORT) || 8280;

if (BACKEND_PORT === FRONTEND_PORT || BACKEND_PORT === FRONTEND_PORT + 1) {
  process.stderr.write(`[formstarter] error: FORMSTARTER_PORT is ${BACKEND_PORT}, a port the window takes (${FRONTEND_PORT} for the window, ${FRONTEND_PORT + 1} for its preview), so the window would send its engine requests to itself. Unset FORMSTARTER_PORT to use 8280, or set it to another free port.\n`);
  process.exit(1);
}

async function claimKey(): Promise<string> {
  try {
    const res = await fetch(`http://127.0.0.1:${BACKEND_PORT}/api/window/key`, { method: 'POST', signal: AbortSignal.timeout(3000) });
    if (!res.ok) return '';
    const body = (await res.json()) as { key?: unknown };
    return typeof body.key === 'string' && /^[A-Za-z0-9_-]+$/.test(body.key) ? body.key : '';
  } catch {
    return '';
  }
}

async function withKey(html: string): Promise<string> {
  const key = await claimKey();
  return key ? html.replace('</head>', `  <meta name="formstarter-token" content="${key}">\n</head>`) : html;
}

const tokenMeta = (): Plugin => ({
  name: 'formstarter-token-meta',
  apply: 'serve',
  transformIndexHtml: {
    order: 'pre',
    handler: (html) => withKey(html),
  },
  configurePreviewServer(server) {
    server.middlewares.use((req, res, next) => {
      const path = (req.url ?? '').split('?')[0];
      if (req.method !== 'GET' || (path !== '/' && path !== '/index.html')) {
        next();
        return;
      }
      let html: string;
      try {
        html = readFileSync(join(server.config.root, server.config.build.outDir, 'index.html'), 'utf8');
      } catch {
        next();
        return;
      }
      void withKey(html).then((page) => {
        res.setHeader('Content-Type', 'text/html; charset=utf-8');
        res.setHeader('Cache-Control', 'no-store');
        res.end(page);
      });
    });
  },
});

const proxy = {
  '/api': {
    target: `http://127.0.0.1:${BACKEND_PORT}`,
    changeOrigin: true,
    ws: true,
  },
};

export default defineConfig({
  root: '.',
  publicDir: 'public',
  plugins: [tokenMeta()],
  server: {
    port: FRONTEND_PORT,
    host: false,
    strictPort: true,
    proxy,
  },
  preview: {
    port: FRONTEND_PORT + 1,
    host: false,
    strictPort: true,
    proxy,
  },
  build: {
    outDir: 'dist',
    sourcemap: true,
    target: 'es2022',
  },
});
