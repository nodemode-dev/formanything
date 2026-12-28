import '../home/studio.css';
import './projects.css';
import { ago, esc, icon, listState, onAndroid, patchList, qs, saveProjectCopy, setAttr, setText } from '../../shell';
import type { KeyedSpec, PaneDef, Project, ProjectsState, ShellContext } from '../../shell';
import { actOn, cardSpec } from '../home/cards';
import { forgetIcons, kindHue, paintIcon } from '../home/art';
import { HI } from '../home/strings';
import { PS } from './strings';

type View = 'cards' | 'table';
const VIEW_KEY = 'formanything.projects.view';
const COPIED_MS = 1400;

function storedView(): View {
  try {
    return localStorage.getItem(VIEW_KEY) === 'table' ? 'table' : 'cards';
  } catch {
    return 'cards';
  }
}

function keepView(v: View): void {
  try {
    localStorage.setItem(VIEW_KEY, v);
  } catch {
    return;
  }
}

function render(el: HTMLElement, view: View): void {
  const c = PS.cols;
  el.innerHTML = `
    <div class="studio-fill projects" data-view="${view}">
      <header class="studio-head">
        <span class="studio-mark">${icon('folder')}</span>
        <div class="studio-title"><h1>${esc(PS.title)}</h1><p title="${esc(PS.lead)}">${esc(PS.lead)}</p></div>
        <div class="studio-acts">
          <span class="projects-count" aria-live="polite">&nbsp;</span>
          <div class="segbar" role="group" aria-label="${esc(PS.view)}">
            <button type="button" data-view="cards" aria-pressed="${view === 'cards'}">${esc(PS.cards)}</button>
            <button type="button" data-view="table" aria-pressed="${view === 'table'}">${esc(PS.table)}</button>
          </div>
          <button class="btn" type="button" data-act="new">${icon('new')}<span>${esc(PS.newApp)}</span></button>
        </div>
      </header>
      <div class="studio-body projects-body">
        <div class="list projects-list" data-state="loading" aria-busy="true">
          <div class="projects-cards" aria-label="${esc(PS.title)}"></div>
          <table class="projects-table">
            <thead><tr><th scope="col">${esc(c.name)}</th><th scope="col">${esc(c.kind)}</th><th scope="col">${esc(c.version)}</th><th scope="col">${esc(c.path)}</th><th scope="col">${esc(c.opened)}</th><th scope="col"><span class="sr-only">${esc(c.acts)}</span></th></tr></thead>
            <tbody></tbody>
          </table>
          <div class="list-state"><span class="list-state-text">${esc(PS.loading)}</span></div>
        </div>
        <p class="field-error projects-error" role="status"></p>
      </div>
    </div>`;
}

function rowSpec(ctx: ShellContext): KeyedSpec<Project> {
  return {
    key: (p) => p.id,
    create: () => {
      const tr = document.createElement('tr');
      tr.className = 'projects-row';
      tr.innerHTML = `
        <th scope="row"><span class="projects-name"><span class="projects-icon" aria-hidden="true"></span><b></b><small class="mono"></small></span></th>
        <td><span class="kind projects-kind"></span></td>
        <td class="mono projects-ver"></td>
        <td class="mono projects-path"></td>
        <td class="projects-when"></td>
        <td class="projects-acts">
          <button class="btn sm" type="button" data-act="copy"><span>${esc(onAndroid() ? PS.save : PS.copy)}</span></button>
          <button class="btn ghost icon sm" type="button" data-act="forget">${icon('close')}</button>
          <button class="btn primary sm" type="button" data-act="open">${esc(HI.open)}</button>
        </td>`;
      return tr;
    },
    update: (tr, p) => {
      setAttr(tr, 'data-kind-hue', kindHue(p.kind));
      setAttr(tr, 'data-missing', p.exists ? null : '');
      setAttr(tr, 'aria-current', ctx.projects.state().currentId === p.id ? 'true' : null);
      paintIcon(qs(tr, '.projects-icon'), ctx, p);
      setText(qs(tr, '.projects-name b'), p.name);
      setText(qs(tr, '.projects-name small'), p.id);
      setText(qs(tr, '.projects-kind'), p.kind ?? HI.noKind);
      setText(qs(tr, '.projects-ver'), p.version ?? '');
      const path = qs(tr, '.projects-path');
      setText(path, p.path);
      setAttr(path, 'title', p.path);
      setText(qs(tr, '.projects-when'), p.exists ? ago(p.opened_at) : HI.missing);
      const open = qs<HTMLButtonElement>(tr, '[data-act="open"]');
      if (open.disabled === p.exists) open.disabled = !p.exists;
      setAttr(open, 'aria-label', HI.openLabel(p.name));
      const forget = qs(tr, '[data-act="forget"]');
      setAttr(forget, 'aria-label', HI.forgetLabel(p.name));
      setAttr(forget, 'title', HI.forget);
      setAttr(qs(tr, '[data-act="copy"]'), 'aria-label', onAndroid() ? PS.saveLabel(p.name) : PS.copyLabel(p.name));
    },
  };
}

function mount(el: HTMLElement, ctx: ShellContext): () => void {
  let view = storedView();
  render(el, view);
  const root = qs(el, '.projects');
  const list = qs(el, '.projects-list');
  const cards = qs(el, '.projects-cards');
  const rows = qs(el, '.projects-table tbody');
  const count = qs(el, '.projects-count');
  const error = qs(el, '.projects-error');
  const cardsSpec = cardSpec(ctx);
  const rowsSpec = rowSpec(ctx);
  let shown: Project[] = [];
  const copied = new WeakMap<HTMLElement, number>();

  function paint(s: ProjectsState): void {
    shown = s.list;
    patchList(cards, shown, cardsSpec);
    patchList(rows, shown, rowsSpec);
    setText(count, s.state === 'ready' ? PS.count(shown.length) : ' ');
    if (s.state === 'loading') listState(list, 'loading', PS.loading);
    else if (s.state === 'error' && !shown.length) listState(list, 'error', s.error);
    else if (!shown.length) listState(list, 'empty', PS.empty);
    else listState(list, 'ready');
  }

  function setView(v: View): void {
    if (v === view) return;
    view = v;
    keepView(v);
    setAttr(root, 'data-view', v);
    for (const b of el.querySelectorAll<HTMLButtonElement>('.segbar [data-view]')) setAttr(b, 'aria-pressed', String(b.dataset.view === v));
  }

  const acts = {
    error: (text: string) => setText(error, text),
    after(what: 'open' | 'forget', _p: Project, next: Project | undefined) {
      if (what !== 'forget') return;
      const box = view === 'table' ? rows : cards;
      const target = next ? box.querySelector<HTMLElement>(`[data-key="${CSS.escape(next.id)}"] [data-act="forget"]`) : null;
      (target ?? qs<HTMLElement>(el, '[data-act="new"]')).focus();
    },
  };

  async function copy(btn: HTMLElement, p: Project): Promise<void> {
    try {
      await navigator.clipboard.writeText(p.path);
    } catch {
      setText(error, p.path);
      return;
    }
    const label = qs(btn, 'span');
    setText(label, PS.copied);
    window.clearTimeout(copied.get(btn));
    copied.set(btn, window.setTimeout(() => setText(label, PS.copy), COPIED_MS));
  }

  el.addEventListener('click', (ev) => {
    const t = ev.target as HTMLElement;
    const seg = t.closest<HTMLElement>('.segbar [data-view]');
    if (seg) return setView(seg.dataset.view === 'table' ? 'table' : 'cards');
    if (t.closest('[data-act="new"]') && !t.closest('[data-key]')) return ctx.openPane('new', { from: 'projects' });
    const item = t.closest<HTMLElement>('[data-key]');
    if (!item?.dataset.key) return;
    const btn = t.closest<HTMLElement>('button[data-act]');
    const what = btn?.dataset.act ?? (item.classList.contains('home-card') ? 'open' : '');
    if (what === 'copy') {
      const p = shown.find((x) => x.id === item.dataset.key);
      if (p && btn) void (onAndroid() ? saveProjectCopy(p) : copy(btn, p));
    } else if (what === 'open' || what === 'forget') void actOn(ctx, shown, item.dataset.key, what, acts);
  });
  cards.addEventListener('keydown', (ev) => {
    const card = ev.target as HTMLElement;
    if (!card.classList.contains('home-card') || !card.dataset.key || (ev.key !== 'Enter' && ev.key !== ' ')) return;
    ev.preventDefault();
    void actOn(ctx, shown, card.dataset.key, 'open', acts);
  });

  const offIcon = ctx.live.on('icon', () => {
    forgetIcons();
    for (const item of el.querySelectorAll<HTMLElement>('[data-key]')) {
      const p = shown.find((x) => x.id === item.dataset.key);
      const slot = item.querySelector<HTMLElement>('.home-card-icon, .projects-icon');
      if (p && slot) paintIcon(slot, ctx, p, true);
    }
  });
  const offProjects = ctx.projects.watch(paint);
  return () => {
    offProjects();
    offIcon();
  };
}

export const pane: PaneDef = { id: 'projects', title: PS.title, icon: 'folder', order: 2, group: 'studio', mount };
