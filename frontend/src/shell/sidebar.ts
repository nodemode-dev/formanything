import { qs, esc, setAttr } from './dom';
import { icon } from '../icons';
import type { PaneDef } from './types';

const navs = new Map<string, HTMLButtonElement>();

export function buildSidebar(defs: PaneDef[], open: (id: string) => void): void {
  const nav = qs(document, '.fa-side-nav');
  for (const def of defs) {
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

export function markCurrent(id: string): void {
  for (const [key, btn] of navs) setAttr(btn, 'aria-current', key === id ? 'page' : null);
}
