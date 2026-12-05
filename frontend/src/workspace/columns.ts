import { esc, qs, setAttr, setText } from '../shell/dom';
import { storage } from '../shell/storage';
import type { ColumnSpec, Columns, ColumnsSpec, Panel } from './api';
import { W } from './strings';

type Side = 'left' | 'right';

const LIMITS: Record<Side, { min: number; max: number; base: number }> = {
  left: { min: 200, max: 360, base: 240 },
  right: { min: 240, max: 380, base: 300 },
};
const KEY = (side: Side): string => `formanything.ws.${side}`;
const TAB_KEY = (key: string, where: string): string => `formanything.ws.tab.${key}.${where}`;
const STEP_PX = 16;

const widths: Record<Side, number> = { left: LIMITS.left.base, right: LIMITS.right.base };
let host: HTMLElement | null = null;

function clamp(side: Side, w: number): number {
  const l = LIMITS[side];
  return Math.round(Math.max(l.min, Math.min(l.max, w)));
}

function paintWidth(side: Side): void {
  host?.style.setProperty(`--ws-${side}`, `${widths[side]}px`);
}

export function primeWidths(root: HTMLElement): void {
  host = root;
  for (const side of ['left', 'right'] as Side[]) {
    const saved = Number(storage.get(KEY(side)));
    widths[side] = clamp(side, Number.isFinite(saved) && saved > 0 ? saved : LIMITS[side].base);
    paintWidth(side);
  }
}

function setWidth(side: Side, w: number, keep: boolean): void {
  widths[side] = clamp(side, w);
  paintWidth(side);
  if (keep) storage.set(KEY(side), String(widths[side]));
}

function panelHtml(where: string, spec: ColumnSpec): string {
  const tabs = spec.tabs ?? [];
  const head = tabs.length
    ? `<div class="tabs ws-tabs" role="tablist">${tabs.map((t) => `<button type="button" role="tab" class="tab ws-tab" data-tab="${esc(t.id)}" aria-selected="false">${esc(t.title)}${t.count ? '<em class="ws-cnt"></em>' : ''}</button>`).join('')}</div>`
    : `<div class="panel-title title ws-ptitle">${esc(spec.title ?? '')}</div>`;
  const bodies = tabs.length ? tabs.map((t) => `<div class="ws-pb" role="tabpanel" data-tab="${esc(t.id)}" hidden></div>`).join('') : '<div class="ws-pb" data-tab="main"></div>';
  return `<section class="panel ws-panel ws-${where}" data-where="${where}"><div class="panel-head ws-ph"${tabs.length || spec.title ? '' : ' data-bare'}>${head}<div class="panel-acts ws-ph-acts"></div></div>${bodies}</section>`;
}

function splitHtml(side: Side): string {
  return `<div class="splitter ws-split" data-side="${side}" role="separator" aria-orientation="vertical" tabindex="0" title="${esc(W.resize)}" aria-valuemin="${LIMITS[side].min}" aria-valuemax="${LIMITS[side].max}"></div>`;
}

function makePanel(el: HTMLElement, key: string, where: string): Panel {
  const head = qs(el, '.ws-ph');
  const acts = qs(head, '.ws-ph-acts');
  const watchers = new Set<(id: string) => void>();
  const bodies = Array.from(el.querySelectorAll<HTMLElement>(':scope > .ws-pb'));
  const tabs = Array.from(head.querySelectorAll<HTMLButtonElement>('.ws-tab'));
  let current = '';
  const select = (id: string): void => {
    if (!bodies.some((b) => b.dataset.tab === id)) return;
    for (const b of bodies) if (b.hidden !== (b.dataset.tab !== id)) b.hidden = b.dataset.tab !== id;
    for (const t of tabs) setAttr(t, 'aria-selected', t.dataset.tab === id ? 'true' : 'false');
    if (current === id) return;
    current = id;
    if (tabs.length) storage.set(TAB_KEY(key, where), id);
    for (const cb of watchers) cb(id);
  };
  for (const t of tabs) t.addEventListener('click', () => select(t.dataset.tab ?? ''));
  const first = bodies[0]?.dataset.tab ?? 'main';
  const kept = tabs.length ? storage.get(TAB_KEY(key, where)) : null;
  select(kept && bodies.some((b) => b.dataset.tab === kept) ? kept : first);
  return {
    el,
    head,
    acts,
    body: (id?: string) => bodies.find((b) => b.dataset.tab === (id ?? first)) ?? bodies[0],
    select,
    selected: () => current,
    count: (id, n) => setText(head.querySelector(`.ws-tab[data-tab="${CSS.escape(id)}"] .ws-cnt`), n === null ? '' : String(n)),
    onSelect: (cb) => {
      watchers.add(cb);
      return () => watchers.delete(cb);
    },
  };
}

function wireSplit(split: HTMLElement): void {
  const side = split.dataset.side as Side;
  const sign = side === 'left' ? 1 : -1;
  const say = (): void => setAttr(split, 'aria-valuenow', String(widths[side]));
  say();
  split.addEventListener('pointerdown', (e) => {
    if (e.button !== 0) return;
    e.preventDefault();
    split.setPointerCapture(e.pointerId);
    const x0 = e.clientX;
    const w0 = widths[side];
    split.classList.add('is-dragging');
    const move = (m: PointerEvent): void => {
      setWidth(side, w0 + sign * (m.clientX - x0), false);
      say();
    };
    const up = (): void => {
      split.removeEventListener('pointermove', move);
      split.removeEventListener('pointerup', up);
      split.removeEventListener('pointercancel', up);
      split.classList.remove('is-dragging');
      setWidth(side, widths[side], true);
    };
    split.addEventListener('pointermove', move);
    split.addEventListener('pointerup', up);
    split.addEventListener('pointercancel', up);
  });
  split.addEventListener('dblclick', () => {
    setWidth(side, LIMITS[side].base, true);
    say();
  });
  split.addEventListener('keydown', (e) => {
    const d = e.key === 'ArrowLeft' ? -STEP_PX : e.key === 'ArrowRight' ? STEP_PX : 0;
    if (!d) return;
    e.preventDefault();
    setWidth(side, widths[side] + sign * d, true);
    say();
  });
}

export function columns(el: HTMLElement, spec: ColumnsSpec): Columns {
  const left = spec.left || null;
  const right = spec.right || null;
  const shape = `${left ? 'l' : ''}c${right ? 'r' : ''}`;
  el.classList.add('ws-step');
  el.innerHTML = `<div class="ws-cols" data-cols="${shape}">${left ? panelHtml('left', left) + splitHtml('left') : ''}${panelHtml('centre', spec.centre ?? {})}${right ? splitHtml('right') + panelHtml('right', right) : ''}</div>`;
  for (const s of el.querySelectorAll<HTMLElement>('.ws-split')) wireSplit(s);
  return {
    left: left ? makePanel(qs(el, '.ws-left'), spec.key, 'left') : null,
    centre: makePanel(qs(el, '.ws-centre'), spec.key, 'centre'),
    right: right ? makePanel(qs(el, '.ws-right'), spec.key, 'right') : null,
  };
}
