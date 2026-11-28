import { ago, errorText, esc, icon, listState, patchList, qs, setAttr, setText, S } from '../../shell';
import type { KeyedSpec, Project, ProjectsState, ShellContext } from '../../shell';
import { HI } from './strings';

const H = S.home;

function meta(p: Project): string {
  if (!p.exists) return H.missing;
  return [p.version, p.kind, ago(p.opened_at)].filter(Boolean).join(' · ');
}

export function mountRecent(box: HTMLElement, ctx: ShellContext): () => void {
  box.innerHTML = `
    <div class="card-head">${icon('folder')}<h2 id="home-recent">${esc(H.recentTitle)}</h2><span class="chip home-count" data-empty>&nbsp;</span></div>
    <div class="list fixed home-list" data-state="loading" aria-busy="true">
      <ul class="list-rows" aria-labelledby="home-recent"></ul>
      <div class="list-state"><span class="list-state-text">${esc(H.recentLoading)}</span></div>
    </div>
    <div class="field-error home-recent-error" role="status"></div>`;

  const list = qs(box, '.home-list');
  const rows = qs(box, '.list-rows');
  const count = qs(box, '.home-count');
  const error = qs(box, '.home-recent-error');
  let shown: Project[] = [];

  async function act(id: string, what: 'open' | 'forget'): Promise<void> {
    const p = shown.find((x) => x.id === id);
    if (!p) return;
    setText(error, '');
    try {
      if (what === 'open') {
        await ctx.projects.open(p.path);
        ctx.openPane('project');
      } else {
        const at = shown.indexOf(p);
        const next = shown[at + 1] ?? shown[at - 1];
        await ctx.projects.forget(p.id);
        const row = next ? Array.from(rows.children).find((li) => (li as HTMLElement).dataset.key === next.id) : null;
        const target = row?.querySelector<HTMLElement>('.home-row-forget') ?? box.closest('.home')?.querySelector<HTMLElement>('[data-act="new"]');
        target?.focus();
      }
    } catch (err) {
      setText(error, errorText(err));
    }
  }

  const spec: KeyedSpec<Project> = {
    key: (p) => p.id,
    create: () => {
      const li = document.createElement('li');
      li.className = 'home-row';
      li.innerHTML = `
        <span class="home-row-icon">${icon('folder')}</span>
        <span class="home-row-text"><b class="home-row-name"></b><span class="home-row-path mono"></span></span>
        <span class="home-row-meta"></span>
        <button class="btn home-row-open" type="button" data-act="open">${esc(H.open)}</button>
        <button class="btn ghost icon home-row-forget" type="button" data-act="forget">${icon('close')}</button>`;
      return li;
    },
    update: (li, p) => {
      const name = qs(li, '.home-row-name');
      setText(name, p.name);
      setAttr(name, 'title', p.name);
      const path = qs(li, '.home-row-path');
      setText(path, p.path);
      setAttr(path, 'title', p.path);
      setAttr(path, 'id', `home-row-path-${p.id}`);
      const about = qs(li, '.home-row-meta');
      setText(about, meta(p));
      setAttr(about, 'title', meta(p));
      setAttr(li, 'data-missing', p.exists ? null : '');
      setAttr(li, 'aria-current', ctx.projects.state().currentId === p.id ? 'true' : null);
      const open = qs<HTMLButtonElement>(li, '.home-row-open');
      if (open.disabled === p.exists) open.disabled = !p.exists;
      setAttr(open, 'aria-label', H.openLabel(p.name));
      setAttr(open, 'aria-describedby', `home-row-path-${p.id}`);
      setAttr(open, 'title', `${p.path} · ${meta(p)}`);
      const forget = qs(li, '.home-row-forget');
      setAttr(forget, 'aria-label', H.forgetLabel(p.name));
      setAttr(forget, 'aria-describedby', `home-row-path-${p.id}`);
      setAttr(forget, 'title', H.forget);
    },
  };

  rows.addEventListener('click', (ev) => {
    const btn = (ev.target as HTMLElement).closest<HTMLButtonElement>('button[data-act]');
    const li = btn?.closest<HTMLElement>('.home-row');
    if (btn && li?.dataset.key) void act(li.dataset.key, btn.dataset.act as 'open' | 'forget');
  });

  function paint(s: ProjectsState): void {
    shown = s.list;
    patchList(rows, s.list, spec);
    setText(count, s.state === 'ready' ? String(s.list.length) : ' ');
    setAttr(count, 'data-empty', s.state === 'ready' ? null : '');
    if (s.state === 'loading') listState(list, 'loading', H.recentLoading);
    else if (s.state === 'error' && !s.list.length) listState(list, 'error', s.error);
    else if (!s.list.length) listState(list, 'empty', HI.recentEmpty);
    else listState(list, 'ready');
  }

  return ctx.projects.watch(paint);
}
