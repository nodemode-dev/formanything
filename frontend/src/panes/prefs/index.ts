import '../../styles/prefs.css';
import { esc, icon, qs, S } from '../../shell';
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

function mount(el: HTMLElement, ctx: ShellContext): () => void {
  el.innerHTML = `
    <div class="pane-page prefs">
      <header class="pane-head">
        <span class="pane-head-icon">${icon('prefs')}</span>
        <div class="pane-head-text"><h1>${esc(P.title)}</h1><p class="muted" title="${esc(P.lead)}">${esc(P.lead)}</p></div>
        <span></span>
      </header>
      ${SECTIONS.map((s) => `<section class="card prefs-card" data-section="${s.id}" aria-labelledby="prefs-${s.id}">${s.html()}</section>`).join('')}
    </div>`;
  const offs = SECTIONS.map((s) => s.mount(qs(el, `[data-section="${s.id}"]`), ctx));
  return () => offs.forEach((off) => off());
}

export const pane: PaneDef = { id: 'prefs', title: 'Preferences', icon: 'prefs', order: 95, group: 'foot', mount };
