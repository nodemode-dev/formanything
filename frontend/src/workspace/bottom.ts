import { esc, qs, setAttr, setText } from '../shell/dom';
import { storage } from '../shell/storage';
import type { BottomApi, BottomTab } from './api';
import { W } from './strings';
import { glyph } from './glyphs';

const KEY = 'formanything.ws.bottom';
const TABS: BottomTab[] = ['problems', 'build', 'activity'];
const BASE_H = 200;
const MIN_H = 120;
const MAX_SHARE = 0.6;

interface Kept {
  open: boolean;
  h: number;
  tab: BottomTab;
}

function readKept(): Kept {
  try {
    const v = JSON.parse(storage.get(KEY) ?? '{}') as Partial<Kept>;
    return {
      open: v.open === true,
      h: typeof v.h === 'number' && v.h >= MIN_H ? v.h : BASE_H,
      tab: TABS.includes(v.tab as BottomTab) ? (v.tab as BottomTab) : 'problems',
    };
  } catch {
    return { open: false, h: BASE_H, tab: 'problems' };
  }
}

export function mountBottom(box: HTMLElement, ws: HTMLElement): BottomApi {
  const kept = readKept();
  box.innerHTML = `
    <div class="splitter h ws-bsize" role="separator" aria-orientation="horizontal" title="${esc(W.resize)}"></div>
    <div class="panel-head ws-bh">
      <div class="tabs ws-tabs" role="tablist" aria-label="${esc(W.bottom.label)}">${TABS.map((t) => `<button type="button" role="tab" class="tab ws-tab" data-tab="${t}" aria-selected="false">${esc(W.bottom[t])}<em class="ws-cnt"></em></button>`).join('')}</div>
      <div class="panel-acts">${TABS.map((t) => `<div class="ws-bacts" data-tab="${t}" hidden></div>`).join('')}<button type="button" class="ibtn bare ws-fold" aria-expanded="false" title="${esc(W.bottom.open)}">${glyph('chevron-up')}</button></div>
    </div>
    ${TABS.map((t) => `<div class="ws-bb" role="tabpanel" data-tab="${t}" hidden></div>`).join('')}`;
  const fold = qs<HTMLButtonElement>(box, '.ws-fold');
  const size = qs(box, '.ws-bsize');
  const tabs = Array.from(box.querySelectorAll<HTMLButtonElement>('.ws-bh .ws-tab'));
  const bodies = Array.from(box.querySelectorAll<HTMLElement>('.ws-bb'));
  const acts = Array.from(box.querySelectorAll<HTMLElement>('.ws-bacts'));
  let open = kept.open;
  let height = kept.h;
  let tab = kept.tab;

  const save = (): void => storage.set(KEY, JSON.stringify({ open, h: height, tab }));
  const limit = (h: number): number => Math.round(Math.max(MIN_H, Math.min(h, Math.max(MIN_H, ws.clientHeight * MAX_SHARE || h))));

  function paint(): void {
    setAttr(ws, 'data-bottom', open ? 'open' : 'folded');
    ws.style.setProperty('--ws-bottom-h', `${height}px`);
    setAttr(fold, 'aria-expanded', open ? 'true' : 'false');
    setAttr(fold, 'title', open ? W.bottom.close : W.bottom.open);
    for (const t of tabs) setAttr(t, 'aria-selected', open && t.dataset.tab === tab ? 'true' : 'false');
    for (const b of bodies) if (b.hidden !== (b.dataset.tab !== tab)) b.hidden = b.dataset.tab !== tab;
    for (const a of acts) if (a.hidden !== (!open || a.dataset.tab !== tab)) a.hidden = !open || a.dataset.tab !== tab;
  }

  const api: BottomApi = {
    tab: (id) => bodies.find((b) => b.dataset.tab === id) ?? bodies[0],
    acts: (id) => acts.find((a) => a.dataset.tab === id) ?? acts[0],
    selected: () => tab,
    show(id) {
      if (id && TABS.includes(id)) tab = id;
      open = true;
      paint();
      save();
    },
    hide() {
      open = false;
      paint();
      save();
    },
    toggle() {
      if (open) api.hide();
      else api.show();
    },
    isOpen: () => open,
    count: (id, n) => setText(box.querySelector(`.ws-bh .ws-tab[data-tab="${id}"] .ws-cnt`), n === null ? '' : String(n)),
  };

  for (const t of tabs) t.addEventListener('click', () => {
    const id = t.dataset.tab as BottomTab;
    if (open && tab === id) api.hide();
    else api.show(id);
  });
  fold.addEventListener('click', () => api.toggle());

  size.addEventListener('pointerdown', (e) => {
    if (e.button !== 0 || !open) return;
    e.preventDefault();
    size.setPointerCapture(e.pointerId);
    const y0 = e.clientY;
    const h0 = height;
    size.classList.add('is-dragging');
    const move = (m: PointerEvent): void => {
      height = limit(h0 - (m.clientY - y0));
      ws.style.setProperty('--ws-bottom-h', `${height}px`);
    };
    const up = (): void => {
      size.removeEventListener('pointermove', move);
      size.removeEventListener('pointerup', up);
      size.removeEventListener('pointercancel', up);
      size.classList.remove('is-dragging');
      save();
    };
    size.addEventListener('pointermove', move);
    size.addEventListener('pointerup', up);
    size.addEventListener('pointercancel', up);
  });
  size.addEventListener('dblclick', () => {
    height = BASE_H;
    paint();
    save();
  });

  paint();
  return api;
}
