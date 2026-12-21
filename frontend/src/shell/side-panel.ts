import { icon } from '../icons';
import { qs, setAttr } from './dom';
import { readScale } from './ui-scale';
import { storage } from './storage';

const WIDTH_KEY = 'formanything.sidePanel';
const HIDDEN_KEY = 'formanything.sidePanelHidden';
const MIN = 180;
const MAX = 420;
const NORMAL = 232;
const COLLAPSE = 120;
const T = {
  resize: 'Resize the side panel',
  resizeTip: 'Drag to resize, double-click to reset',
  hide: 'Hide the side panel',
  show: 'Show the side panel',
};

let width = NORMAL;
let seam: HTMLElement;
let hide: HTMLButtonElement;
let show: HTMLButtonElement;

export const sideHidden = (): boolean => document.documentElement.dataset.side === 'hidden';

function paint(next: number): void {
  width = Math.round(Math.max(MIN, Math.min(MAX, next)));
  const px = `${width}px`;
  if (document.documentElement.style.getPropertyValue('--side-w') !== px) document.documentElement.style.setProperty('--side-w', px);
  setAttr(seam, 'aria-valuenow', String(width));
}

function save(): void {
  storage.set(WIDTH_KEY, `${width}px`);
  storage.set(HIDDEN_KEY, sideHidden() ? '1' : '0');
}

function setHidden(on: boolean): void {
  const at = document.activeElement;
  const inside = !!at && (at === hide || at === show || at === seam || !!at.closest('.fa-side'));
  setAttr(document.documentElement, 'data-side', on ? 'hidden' : null);
  save();
  if (inside) (on ? show : hide).focus({ preventScroll: true });
}

export function toggleSide(): void {
  setHidden(!sideHidden());
}

function tab(cls: string, art: string, label: string, act: () => void): HTMLButtonElement {
  const el = document.createElement('button');
  el.type = 'button';
  el.className = `fa-side-tab ${cls}`;
  el.title = label;
  el.setAttribute('aria-label', label);
  el.innerHTML = icon(art);
  el.addEventListener('click', act);
  return el;
}

function drag(ev: PointerEvent): void {
  if (ev.button !== 0) return;
  ev.preventDefault();
  seam.setPointerCapture(ev.pointerId);
  seam.classList.add('is-dragging');
  const zoom = '__TAURI_INTERNALS__' in window ? 1 : readScale();
  const from = ev.clientX;
  const start = width;
  const stop = new AbortController();
  const end = (): void => {
    stop.abort();
    seam.classList.remove('is-dragging');
    save();
  };
  seam.addEventListener('pointermove', (at) => {
    const raw = start + (at.clientX - from) / zoom;
    if (raw >= COLLAPSE) return paint(raw);
    paint(start);
    end();
    setHidden(true);
  }, { signal: stop.signal });
  seam.addEventListener('pointerup', end, { signal: stop.signal });
  seam.addEventListener('pointercancel', end, { signal: stop.signal });
}

export function mountSidePanel(): void {
  seam = document.createElement('div');
  seam.className = 'fa-side-seam';
  seam.tabIndex = 0;
  seam.title = T.resizeTip;
  for (const [name, value] of [['role', 'separator'], ['aria-orientation', 'vertical'], ['aria-label', T.resize], ['aria-valuemin', String(MIN)], ['aria-valuemax', String(MAX)]]) seam.setAttribute(name, value);
  hide = tab('fa-side-hide', 'chevron-left', T.hide, () => setHidden(true));
  show = tab('fa-side-show', 'chevron', T.show, () => setHidden(false));
  qs(document, '.fa-side').after(seam, hide, show);
  const kept = parseFloat(storage.get(WIDTH_KEY) ?? '');
  paint(Number.isFinite(kept) ? kept : NORMAL);
  seam.addEventListener('pointerdown', drag);
  seam.addEventListener('dblclick', () => {
    paint(NORMAL);
    save();
  });
  seam.addEventListener('keydown', (ev) => {
    const by = ev.shiftKey ? 32 : 8;
    const to = { ArrowRight: width + by, ArrowLeft: width - by, Home: MIN, End: MAX, Enter: NORMAL }[ev.key];
    if (to === undefined) return;
    ev.preventDefault();
    paint(to);
    save();
  });
}
