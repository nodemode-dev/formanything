import { ago, errorText, esc, icon, listState, patchList, qs, setAttr, setText } from '../../shell';
import type { KeyedSpec, Project, ShellContext } from '../../shell';
import { I } from './strings';
import type { Brief, Model } from './model';

type Row = { key: string; brief?: Brief; project?: Project };

const REFRESH_MS = 300;

function label(b: Brief): string {
  if (b.name) return b.name;
  const words = b.words.replace(/\s+/g, ' ').trim();
  return words ? (words.length > 80 ? `${words.slice(0, 79)}…` : words) : I.noWords;
}

export function mountIdeas(box: HTMLElement, ctx: ShellContext, m: Model, write: (p: Project) => Promise<void>, open: (idea: string) => Promise<unknown>, fresh: () => Promise<void>): { refresh(): void; stop(): void } {
  box.innerHTML = `
    <div class="panel-head"><h2 class="panel-title" id="idea-ideas-title">${esc(I.ideasTitle)}</h2>
      <div class="panel-acts"><button class="btn sm idea-new" type="button" data-act="fresh">${icon('plus')}<span>${esc(I.newIdeaTitle)}</span></button></div>
    </div>
    <div class="panel-body">
      <div class="list idea-list" data-state="loading" aria-busy="true">
        <ul class="list-rows" aria-labelledby="idea-ideas-title"></ul>
        <div class="list-state"><span class="list-state-text">${esc(I.ideasLoading)}</span></div>
      </div>
      <div class="field-error idea-ideas-error" role="status"></div>
    </div>`;
  const list = qs(box, '.idea-list');
  const rows = qs(box, '.list-rows');
  const error = qs(box, '.idea-ideas-error');
  let briefs: Brief[] = [];
  let loaded = false;
  let timer = 0;
  let shown: Row[] = [];

  const spec: KeyedSpec<Row> = {
    key: (r) => r.key,
    create: () => {
      const li = document.createElement('li');
      li.className = 'row-card idea-row';
      li.innerHTML = `
        <span class="row-card-icon idea-row-icon"></span>
        <span class="row-card-main idea-row-text"><b class="idea-row-name"></b><small class="idea-row-meta"></small></span>
        <button class="btn sm idea-row-go" type="button" data-act="go"></button>`;
      return li;
    },
    update: (li, r) => {
      const current = !!r.brief && r.brief.idea === m.current()?.idea;
      const name = r.brief ? label(r.brief) : r.project?.name ?? '';
      const meta = r.brief
        ? I.ideaRow(r.brief.project ? I.forProject(I.state[r.brief.state], r.brief.project) : I.state[r.brief.state], ago(r.brief.updated_at))
        : I.noBrief;
      const glyph = qs(li, '.idea-row-icon');
      const want = r.brief ? 'idea' : 'folder';
      if (glyph.dataset.icon !== want) {
        glyph.dataset.icon = want;
        glyph.innerHTML = icon(want);
      }
      const nameEl = qs(li, '.idea-row-name');
      setText(nameEl, name);
      setAttr(nameEl, 'title', name);
      setText(qs(li, '.idea-row-meta'), meta);
      setAttr(li, 'aria-current', current ? 'true' : null);
      const go = qs<HTMLButtonElement>(li, '.idea-row-go');
      setText(go, r.brief ? (current ? I.shown : I.open) : I.writeBrief);
      setAttr(go, 'aria-disabled', current ? 'true' : null);
      setAttr(go, 'aria-label', `${r.brief ? (current ? I.shown : I.open) : I.writeBrief}: ${name}`);
    },
  };

  function paint(): void {
    const tied = new Set(briefs.map((b) => b.project).filter(Boolean));
    const lacking = ctx.projects.state().list.filter((p) => p.exists && !tied.has(p.id));
    shown = loaded && ctx.projects.state().state !== 'loading' ? [...briefs.map((b) => ({ key: b.idea, brief: b })), ...lacking.map((p) => ({ key: `p:${p.id}`, project: p }))] : [];
    patchList(rows, shown, spec);
    if (!loaded) listState(list, 'loading', I.ideasLoading);
    else if (!shown.length) listState(list, 'empty', I.ideasEmpty);
    else listState(list, 'ready');
  }

  async function load(): Promise<void> {
    try {
      const got = await ctx.engine.get<{ ideas: Brief[] }>('/api/ideas');
      briefs = (Array.isArray(got.ideas) ? got.ideas : []).sort((a, b) => String(a.created_at ?? '').localeCompare(String(b.created_at ?? '')) || a.idea.localeCompare(b.idea));
      loaded = true;
      setText(error, '');
    } catch (err) {
      if (!loaded) return;
      setText(error, errorText(err));
    }
    paint();
  }

  function refresh(): void {
    window.clearTimeout(timer);
    timer = window.setTimeout(() => void load(), REFRESH_MS);
  }

  rows.addEventListener('click', async (ev) => {
    const li = (ev.target as HTMLElement).closest<HTMLElement>('.idea-row');
    const btn = li?.querySelector<HTMLButtonElement>('button[data-act="go"]');
    const row = shown.find((r) => r.key === li?.dataset.key);
    if (!btn || !row || btn.getAttribute('aria-disabled') === 'true') return;
    setText(error, '');
    try {
      if (row.brief) await open(row.brief.idea);
      else if (row.project) await write(row.project);
      refresh();
    } catch (err) {
      setText(error, errorText(err));
    }
  });

  qs(box, '[data-act="fresh"]').addEventListener('click', () => void fresh().then(paint));

  const offModel = m.watch(() => {
    if (!loaded) return;
    const b = m.current();
    if (b && !briefs.some((x) => x.idea === b.idea)) refresh();
    else if (b) briefs = briefs.map((x) => (x.idea === b.idea ? b : x));
    paint();
  });
  const offProjects = ctx.projects.watch(() => paint());
  const offEngine = ctx.engine.watch((s) => {
    if (s.state === 'up') void load();
  });
  return {
    refresh,
    stop() {
      window.clearTimeout(timer);
      offEngine();
      offProjects();
      offModel();
    },
  };
}
