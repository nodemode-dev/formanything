import { qs, esc, setAttr } from './dom';
import { storage } from './storage';
import { icon } from '../icons';
import { S } from '../strings';
import type { PaneDef, ShellContext } from './types';
import { STEP_PANES } from '../workspace/steps';

const LAST_PANE = 'formanything.pane';

interface Slot {
  def: PaneDef;
  el: HTMLElement;
  mounted: boolean;
  cleanup?: () => void;
}

const slots = new Map<string, Slot>();
const listeners = new Set<(id: string) => void>();
let activeId = '';

export function discoverPanes(): PaneDef[] {
  const mods = import.meta.glob<{ pane?: PaneDef }>('../panes/*/index.ts', { eager: true });
  const found: PaneDef[] = [];
  for (const [path, mod] of Object.entries(mods)) {
    const def = mod.pane;
    if (!def || typeof def.mount !== 'function' || !def.id) {
      console.warn(`FormAnything: ${path} exports no pane`);
      continue;
    }
    if (found.some((p) => p.id === def.id)) {
      console.warn(`FormAnything: duplicate pane id ${def.id} in ${path}`);
      continue;
    }
    found.push(def);
  }
  return found.sort((a, b) => a.order - b.order || a.title.localeCompare(b.title));
}

export function isStep(def: PaneDef): boolean {
  return (def.place ?? (STEP_PANES.has(def.id) ? 'step' : 'studio')) === 'step';
}

export function buildPaneHost(defs: PaneDef[]): void {
  const host = qs(document, '.fa-main');
  const stage = qs(document, '.fa-ws-stage');
  for (const def of defs) {
    const el = document.createElement('section');
    el.className = 'fa-pane';
    el.dataset.pane = def.id;
    el.setAttribute('aria-label', def.title);
    el.tabIndex = -1;
    if (isStep(def)) stage.insertBefore(el, stage.querySelector('.fa-ws-empty'));
    else host.insertBefore(el, host.querySelector('.fa-ws'));
    slots.set(def.id, { def, el, mounted: false });
  }
  if (!defs.length) {
    host.innerHTML = `<div class="fa-empty">${icon('panes')}<h3>${esc(S.shell.noPanes)}</h3><p>${esc(S.shell.noPanesText)}</p></div>`;
  }
}

function mount(slot: Slot, ctx: ShellContext): void {
  if (slot.mounted) return;
  slot.mounted = true;
  try {
    const out = slot.def.mount(slot.el, ctx);
    if (typeof out === 'function') slot.cleanup = out;
  } catch (err) {
    console.error(err);
    const msg = err instanceof Error ? err.message : String(err);
    slot.el.innerHTML = `<div class="fa-empty">${icon('error')}<h3>${esc(S.shell.paneFailed(slot.def.title))}</h3><p>${esc(msg)}</p></div>`;
  }
}

export function mountAll(ctx: ShellContext): void {
  for (const slot of slots.values()) mount(slot, ctx);
}

export function showPane(id: string): boolean {
  const slot = slots.get(id);
  if (!slot) return false;
  if (activeId === id) return true;
  const prev = slots.get(activeId);
  if (prev) setAttr(prev.el, 'data-active', null);
  setAttr(slot.el, 'data-active', '');
  setAttr(qs(document, '.fa-main'), 'data-frame', isStep(slot.def) ? 'project' : 'studio');
  activeId = id;
  storage.set(LAST_PANE, id);
  const hash = `#/${id}`;
  if (location.hash !== hash) history.replaceState(null, '', hash);
  document.title = id === 'home' ? 'FormAnything' : `${slot.def.title} · FormAnything`;
  for (const cb of listeners) cb(id);
  return true;
}

export function onPaneChange(cb: (id: string) => void): void {
  listeners.add(cb);
}

export function hashPane(): string {
  return location.hash.replace(/^#\/?/, '').split(/[/?]/)[0] ?? '';
}

export function initialPane(defs: PaneDef[]): string {
  const fromHash = hashPane();
  if (slots.has(fromHash)) return fromHash;
  const last = storage.get(LAST_PANE);
  if (last && slots.has(last)) return last;
  if (slots.has('idea') && !storage.get('formanything.project')) return 'idea';
  if (slots.has('home')) return 'home';
  return defs[0]?.id ?? '';
}

export function activePane(): string {
  return activeId;
}

export function paneTitle(id: string): string {
  return slots.get(id)?.def.title ?? '';
}

export function hasPane(id: string): boolean {
  return slots.has(id);
}

export function paneIsStep(id: string): boolean {
  const slot = slots.get(id);
  return slot ? isStep(slot.def) : false;
}
