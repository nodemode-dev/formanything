import { qs, esc, setAttr } from './dom';
import { icon } from '../icons';
import type { PaneDef, PaneGroup } from './types';

const navs = new Map<string, HTMLButtonElement>();
const STEPS_FROM = 30;

export function paneGroup(def: PaneDef): PaneGroup {
  if (def.group) return def.group;
  return def.order >= STEPS_FROM ? 'steps' : 'studio';
}

export function buildSidebar(defs: PaneDef[], open: (id: string) => void): void {
  for (const def of defs) {
    const nav = qs(document, `.fa-side-group[data-group="${paneGroup(def)}"] .fa-side-nav`);
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'fa-nav';
    btn.dataset.nav = def.id;
    btn.title = def.title;
    btn.innerHTML = `${def.icon.startsWith('<svg') ? def.icon : icon(def.icon)}<span class="label">${esc(def.title)}</span>`;
    btn.addEventListener('click', () => open(def.id));
    navs.set(def.id, btn);
    nav.append(btn);
  }
}

export function markAgent(id: string, text: string): void {
  for (const [key, btn] of navs) {
    const here = key === id && text !== '';
    setAttr(btn, 'data-agent', here ? '' : null);
    const label = btn.querySelector('.label')?.textContent ?? '';
    setAttr(btn, 'title', here ? `${label} · ${text}` : label);
  }
}

export function markCurrent(id: string): void {
  for (const [key, btn] of navs) setAttr(btn, 'aria-current', key === id ? 'page' : null);
}
