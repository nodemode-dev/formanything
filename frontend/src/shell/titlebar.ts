import { icon } from '../icons';
import { qs, setAttr, setHtml } from './dom';
import { onMac } from './platform';

type Mode = 'own' | 'desktop' | 'mac' | 'none';
type Api = typeof import('@tauri-apps/api/window');
type Edge = 'North' | 'South' | 'East' | 'West' | 'NorthEast' | 'NorthWest' | 'SouthEast' | 'SouthWest';

const EDGES: Edge[] = ['North', 'South', 'East', 'West', 'NorthEast', 'NorthWest', 'SouthEast', 'SouthWest'];
const T = { minimize: 'Minimise', maximize: 'Maximise', restore: 'Restore', close: 'Close' };
const listeners = new Set<(mode: Mode) => void>();
let api: Api | null = null;

export function titlebarMode(): Mode {
  if (!('__TAURI_INTERNALS__' in window)) return 'none';
  if (onMac()) return 'mac';
  const given = (window as Window & { __FORMANYTHING_TITLEBAR?: string }).__FORMANYTHING_TITLEBAR;
  return given === 'desktop' ? 'desktop' : 'own';
}

let mode: Mode = 'none';

function paintMode(next: Mode): void {
  mode = next;
  const root = document.documentElement;
  root.classList.toggle('has-own-titlebar', next === 'own');
  root.classList.toggle('has-desktop-titlebar', next === 'desktop');
  for (const cb of listeners) cb(next);
}

export function watchTitlebar(cb: (mode: Mode) => void): () => void {
  listeners.add(cb);
  cb(mode);
  return () => listeners.delete(cb);
}

async function win() {
  api ??= await import('@tauri-apps/api/window');
  return api.getCurrentWindow();
}

export function minimizeWindow(): void {
  void win().then((w) => w.minimize()).catch(() => undefined);
}

export function toggleMaximizeWindow(): void {
  void win().then((w) => w.toggleMaximize()).catch(() => undefined);
}

export function canUseWindow(): boolean {
  return mode !== 'none';
}

export async function useDesktopTitlebar(on: boolean): Promise<void> {
  const { invoke } = await import('@tauri-apps/api/core');
  const got = await invoke<{ mode: Mode }>('titlebar_set', { desktop: on });
  paintMode(got.mode);
}

export function mountTitlebar(): void {
  paintMode(titlebarMode());
  if (mode === 'none' || mode === 'mac') return;
  const box = qs(document, '.fa-caption');
  const min = qs<HTMLButtonElement>(box, '[data-caption="min"]');
  const max = qs<HTMLButtonElement>(box, '[data-caption="max"]');
  const close = qs<HTMLButtonElement>(box, '[data-caption="close"]');
  setHtml(min, icon('minimize'));
  setHtml(close, icon('close'));
  setAttr(min, 'aria-label', T.minimize);
  setAttr(min, 'title', T.minimize);
  setAttr(close, 'aria-label', T.close);
  setAttr(close, 'title', T.close);
  let wide: boolean | null = null;
  const paintMax = async () => {
    const now = await win().then((w) => w.isMaximized()).catch(() => false);
    if (now === wide) return;
    wide = now;
    setHtml(max, icon(now ? 'restore' : 'maximize'));
    setAttr(max, 'aria-label', now ? T.restore : T.maximize);
    setAttr(max, 'title', now ? T.restore : T.maximize);
  };
  min.addEventListener('click', minimizeWindow);
  max.addEventListener('click', toggleMaximizeWindow);
  close.addEventListener('click', () => void win().then((w) => w.close()));
  window.addEventListener('resize', () => void paintMax());
  void paintMax();
  for (const grip of document.querySelectorAll<HTMLElement>('.fa-edges .fa-edge')) {
    const edge = grip.dataset.edge as Edge | undefined;
    if (!edge || !EDGES.includes(edge)) continue;
    grip.addEventListener('mousedown', (ev) => {
      if (ev.button !== 0 || mode !== 'own' || wide) return;
      ev.preventDefault();
      void win().then((w) => w.startResizeDragging(edge as never)).catch(() => undefined);
    });
  }
}
