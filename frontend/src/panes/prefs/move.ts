import { storage } from '../../shell/storage';

const SIDE = 48;
const FOOT = 44;

export function movable(frame: HTMLElement, head: HTMLElement, key: string): () => void {
  let x = 0;
  let y = 0;
  const put = (wantX: number, wantY: number): void => {
    const box = frame.getBoundingClientRect();
    if (!box.width) return;
    const zoom = box.width / frame.offsetWidth || 1;
    const left = box.left / zoom - x;
    const top = box.top / zoom - y;
    const wide = window.innerWidth / zoom;
    const high = window.innerHeight / zoom;
    x = Math.round(Math.max(SIDE - left - box.width / zoom, Math.min(wide - SIDE - left, wantX)));
    y = Math.round(Math.max(-top, Math.min(high - FOOT - top, wantY)));
    const to = x || y ? `${x}px ${y}px` : '';
    if (frame.style.translate !== to) frame.style.translate = to;
  };
  try {
    const kept = JSON.parse(storage.get(key) ?? 'null') as { x?: unknown; y?: unknown } | null;
    if (kept && typeof kept.x === 'number' && typeof kept.y === 'number') [x, y] = [kept.x, kept.y];
    frame.style.translate = x || y ? `${x}px ${y}px` : '';
  } catch {
    x = 0;
  }
  head.addEventListener('pointerdown', (ev) => {
    if (ev.button !== 0 || (ev.target as Element).closest('button')) return;
    ev.preventDefault();
    head.setPointerCapture(ev.pointerId);
    const zoom = frame.getBoundingClientRect().width / frame.offsetWidth || 1;
    const from = { x: ev.clientX, y: ev.clientY, left: x, top: y };
    const stop = new AbortController();
    const end = (): void => {
      stop.abort();
      storage.set(key, JSON.stringify({ x, y }));
    };
    head.addEventListener('pointermove', (at) => put(from.left + (at.clientX - from.x) / zoom, from.top + (at.clientY - from.y) / zoom), { signal: stop.signal });
    head.addEventListener('pointerup', end, { signal: stop.signal });
    head.addEventListener('pointercancel', end, { signal: stop.signal });
  });
  window.addEventListener('resize', () => put(x, y));
  return () => put(x, y);
}
