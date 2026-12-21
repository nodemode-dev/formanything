import '../../styles/prefs.css';
import { esc, icon, qs, setAttr, setText, S } from '../../shell';
import { storage } from '../../shell/storage';
import { closePopout, onPopout } from '../../shell/panes';
import type { PaneDef, ShellContext } from '../../shell';
import type { PrefsSection } from './section';
import { look } from './look';
import { licence } from './licence';
import { data } from './data';
import { registry } from './registry';
import { keys } from './keys';
import { trust } from './trust';
import { tools } from './tools';
import { providersSection } from './providers';
import { dockSection } from './dock';
import { movable } from './move';

const P = S.prefs;
const SECTIONS: PrefsSection[] = [look, licence, data, tools, providersSection, dockSection, registry, keys, trust];

const KEPT = 'formanything.prefs.section';
const FOLDED = 'formanything.prefs.rail';
const SPY_QUIET_MS = 700;
let current = storage.get(KEPT) ?? SECTIONS[0].id;

function mount(el: HTMLElement, ctx: ShellContext): () => void {
  if (!SECTIONS.some((s) => s.id === current)) current = SECTIONS[0].id;
  el.setAttribute('role', 'dialog');
  el.setAttribute('aria-modal', 'true');
  el.setAttribute('aria-labelledby', 'prefs-title');
  el.innerHTML = `
    <div class="prefs">
      <nav class="prefs-rail" aria-label="${esc(P.sections)}">
        <div class="prefs-nav-list" role="tablist" aria-orientation="vertical" aria-label="${esc(P.sections)}"></div>
        <button class="prefs-fold" type="button" aria-expanded="true">${icon('chevron')}</button>
      </nav>
      <svg class="prefs-wire" aria-hidden="true"><path class="prefs-wire-shade"></path><path class="prefs-wire-line"></path></svg>
      <span class="prefs-port" aria-hidden="true"></span>
      <header class="prefs-head">
        <span class="prefs-head-icon">${icon('prefs')}</span>
        <div class="prefs-head-text"><h1 id="prefs-title">${esc(P.title)}</h1><p class="prefs-lead" title="${esc(P.lead)}">${esc(P.lead)}</p></div>
        <button class="btn prefs-done" type="button">${esc(P.done)}</button>
      </header>
      <div class="prefs-pages">
        ${SECTIONS.map((s) => `<section class="prefs-card" data-section="${s.id}" role="tabpanel" aria-labelledby="prefs-${s.id}">${s.html()}</section>`).join('')}
      </div>
    </div>`;
  const frame = qs(el, '.prefs');
  const pages = qs(el, '.prefs-pages');
  const head = qs(el, '.prefs-head');
  const rail = qs(el, '.prefs-rail');
  const port = qs(el, '.prefs-port');
  const fold = qs<HTMLButtonElement>(el, '.prefs-fold');
  const shade = qs<SVGPathElement>(el, '.prefs-wire-shade');
  const line = qs<SVGPathElement>(el, '.prefs-wire-line');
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
    tab.title = tab.textContent ?? s.id;
    list.append(tab);
  }
  let wireD = '';
  let portY = -1;
  let wireRaf = 0;
  let spyRaf = 0;
  let spyQuiet = 0;
  const drawWire = (): void => {
    const F = frame.getBoundingClientRect();
    const tab = list.querySelector<HTMLElement>('.prefs-tab[aria-selected="true"]');
    if (!F.width || !tab) return;
    const N = list.getBoundingClientRect();
    let T = tab.getBoundingClientRect();
    if (T.top < N.top || T.bottom > N.bottom) {
      list.scrollTop += T.top < N.top ? T.top - N.top - 6 : T.bottom - N.bottom + 6;
      T = tab.getBoundingClientRect();
    }
    const R = rail.getBoundingClientRect();
    const H = head.getBoundingClientRect();
    const py = Math.round(H.bottom - F.top);
    const sx = Math.round(T.right - F.left);
    const ty = Math.round(T.top - F.top + T.height / 2);
    const gap = F.left - R.right;
    const trunk = Math.round(R.right - F.left + gap * 0.45);
    const dy = py - ty;
    const r = Math.min(10, Math.abs(dy) / 2);
    const dir = dy > 0 ? 1 : -1;
    const d = r < 1
      ? `M ${sx} ${ty} H ${trunk} V ${py} H -7`
      : `M ${sx} ${ty} H ${trunk - r} a ${r} ${r} 0 0 ${dir > 0 ? 1 : 0} ${r} ${dir * r} V ${py - dir * r} a ${r} ${r} 0 0 ${dir > 0 ? 0 : 1} ${r} ${dir * r} H -7`;
    if (d !== wireD) {
      wireD = d;
      shade.setAttribute('d', d);
      line.setAttribute('d', d);
    }
    if (py !== portY) {
      portY = py;
      port.style.transform = `translateY(${py}px)`;
    }
  };
  const queueWire = (): void => {
    if (wireRaf) return;
    wireRaf = requestAnimationFrame(() => {
      wireRaf = 0;
      drawWire();
    });
  };
  const mark = (id: string, focus = false) => {
    if (current !== id) {
      current = id;
      storage.set(KEPT, id);
    }
    for (const card of el.querySelectorAll<HTMLElement>('.prefs-card')) card.classList.toggle('is-current', card.dataset.section === id);
    for (const tab of list.querySelectorAll<HTMLButtonElement>('.prefs-tab')) {
      const on = tab.dataset.id === id;
      if (tab.getAttribute('aria-selected') !== String(on)) tab.setAttribute('aria-selected', String(on));
      tab.tabIndex = on ? 0 : -1;
      if (on && focus) tab.focus();
    }
    queueWire();
  };
  const scrollTo = (id: string, behavior: ScrollBehavior) => {
    const card = el.querySelector<HTMLElement>(`.prefs-card[data-section="${id}"]`);
    if (!card) return;
    const want = card.getBoundingClientRect().top - pages.getBoundingClientRect().top + pages.scrollTop - 12;
    const top = Math.max(0, Math.min(want, pages.scrollHeight - pages.clientHeight));
    if (Math.abs(top - pages.scrollTop) < 1) return;
    spyQuiet = performance.now() + SPY_QUIET_MS;
    pages.scrollTo({ top, behavior });
  };
  const show = (id: string, focus = false) => {
    mark(id, focus);
    scrollTo(id, 'smooth');
  };
  const spy = () => {
    if (spyRaf) return;
    spyRaf = requestAnimationFrame(() => {
      spyRaf = 0;
      if (!pages.clientHeight || performance.now() < spyQuiet) return;
      const edge = pages.getBoundingClientRect().top + 24;
      let best = '';
      let bestD = Infinity;
      if (pages.scrollHeight > pages.clientHeight + 4 && pages.scrollTop + pages.clientHeight >= pages.scrollHeight - 2) best = SECTIONS[SECTIONS.length - 1].id;
      else for (const card of el.querySelectorAll<HTMLElement>('.prefs-card')) {
        const top = card.getBoundingClientRect().top;
        const dist = top <= edge ? edge - top : top - edge + 100000;
        if (dist < bestD) {
          bestD = dist;
          best = card.dataset.section ?? '';
        }
      }
      if (best) mark(best);
    });
  };
  let folded = storage.get(FOLDED) === '1';
  const paintFold = () => {
    frame.classList.toggle('is-rail-folded', folded);
    const label = folded ? P.unfoldTabs : P.foldTabs;
    setAttr(fold, 'title', label);
    setAttr(fold, 'aria-label', label);
    setAttr(fold, 'aria-expanded', String(!folded));
  };
  fold.addEventListener('click', () => {
    folded = !folded;
    storage.set(FOLDED, folded ? '1' : '0');
    paintFold();
    queueWire();
  });
  paintFold();
  list.addEventListener('click', (ev) => {
    const tab = (ev.target as Element).closest<HTMLElement>('.prefs-tab');
    if (tab?.dataset.id) show(tab.dataset.id);
  });
  list.addEventListener('keydown', (ev) => {
    const at = SECTIONS.findIndex((s) => s.id === current);
    const to = { ArrowDown: at + 1, ArrowUp: at - 1, Home: 0, End: SECTIONS.length - 1 }[ev.key];
    if (to === undefined) return;
    ev.preventDefault();
    show(SECTIONS[(to + SECTIONS.length) % SECTIONS.length].id, true);
  });
  pages.addEventListener('scroll', spy, { passive: true });
  list.addEventListener('scroll', queueWire, { passive: true });
  qs(el, '.prefs-done').addEventListener('click', () => closePopout());
  const settle = movable(frame, head, 'formanything.prefs.spot');
  const sized = new ResizeObserver(() => drawWire());
  sized.observe(frame);
  window.addEventListener('resize', queueWire);
  onPopout((id, open) => {
    if (id !== 'prefs' || !open) return;
    settle();
    mark(current);
    scrollTo(current, 'auto');
    drawWire();
  });
  const offAt = ctx.onOpen('prefs', (args) => {
    const at = typeof args.section === 'string' ? args.section : '';
    if (!SECTIONS.some((s) => s.id === at)) return;
    mark(at);
    scrollTo(at, 'auto');
  });
  mark(current);
  const offs = SECTIONS.map((s) => s.mount(qs(el, `[data-section="${s.id}"]`), ctx));
  return () => {
    offAt();
    sized.disconnect();
    window.removeEventListener('resize', queueWire);
    offs.forEach((off) => off());
  };
}

export const pane: PaneDef = { id: 'prefs', title: 'Preferences', icon: 'prefs', order: 95, group: 'foot', place: 'popout', mount };
