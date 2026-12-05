import '../../styles/prefs.css';
import { esc, icon, qs, setText, S } from '../../shell';
import { storage } from '../../shell/storage';
import type { PaneDef, ShellContext } from '../../shell';
import type { PrefsSection } from './section';
import { look } from './look';
import { licence } from './licence';
import { data } from './data';
import { registry } from './registry';
import { keys } from './keys';
import { trust } from './trust';
import { tools } from './tools';

const P = S.prefs;
const SECTIONS: PrefsSection[] = [look, licence, data, tools, registry, keys, trust];

const KEPT = 'formanything.prefs.section';
let current = storage.get(KEPT) ?? SECTIONS[0].id;

function mount(el: HTMLElement, ctx: ShellContext): () => void {
  if (!SECTIONS.some((s) => s.id === current)) current = SECTIONS[0].id;
  el.innerHTML = `
    <div class="prefs">
      <nav class="prefs-nav" aria-label="${esc(P.title)}">
        <header class="prefs-nav-head"><span class="prefs-nav-icon">${icon('prefs')}</span><h1>${esc(P.title)}</h1></header>
        <div class="prefs-nav-list" role="tablist" aria-orientation="vertical"></div>
        <p class="prefs-nav-lead" title="${esc(P.lead)}">${esc(P.lead)}</p>
      </nav>
      <div class="prefs-body">
        ${SECTIONS.map((s) => `<section class="prefs-card" data-section="${s.id}" role="tabpanel" aria-labelledby="prefs-${s.id}" hidden>${s.html()}</section>`).join('')}
      </div>
    </div>`;
  const list = qs(el, '.prefs-nav-list');
  for (const s of SECTIONS) {
    const card = qs(el, `[data-section="${s.id}"]`);
    const tab = document.createElement('button');
    tab.type = 'button';
    tab.className = 'prefs-tab';
    tab.dataset.id = s.id;
    tab.setAttribute('role', 'tab');
    tab.innerHTML = `${card.querySelector('.card-head > svg')?.outerHTML ?? ''}<span class="prefs-tab-label"></span>`;
    setText(qs(tab, '.prefs-tab-label'), card.querySelector('.card-head h2')?.textContent ?? s.id);
    list.append(tab);
  }
  const show = (id: string, focus = false) => {
    current = id;
    storage.set(KEPT, id);
    for (const card of el.querySelectorAll<HTMLElement>('.prefs-card')) card.hidden = card.dataset.section !== id;
    for (const tab of list.querySelectorAll<HTMLButtonElement>('.prefs-tab')) {
      const on = tab.dataset.id === id;
      tab.setAttribute('aria-selected', String(on));
      tab.tabIndex = on ? 0 : -1;
      if (on && focus) tab.focus();
    }
  };
  list.addEventListener('click', (ev) => {
    const tab = (ev.target as Element).closest<HTMLElement>('.prefs-tab');
    if (tab?.dataset.id) show(tab.dataset.id);
  });
  list.addEventListener('keydown', (ev) => {
    const step = ev.key === 'ArrowDown' ? 1 : ev.key === 'ArrowUp' ? -1 : 0;
    if (!step) return;
    ev.preventDefault();
    const at = SECTIONS.findIndex((s) => s.id === current);
    show(SECTIONS[(at + step + SECTIONS.length) % SECTIONS.length].id, true);
  });
  show(current);
  const offs = SECTIONS.map((s) => s.mount(qs(el, `[data-section="${s.id}"]`), ctx));
  return () => offs.forEach((off) => off());
}

export const pane: PaneDef = { id: 'prefs', title: 'Preferences', icon: 'prefs', order: 95, group: 'foot', mount };
