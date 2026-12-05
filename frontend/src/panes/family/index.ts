import './family.css';
import { ago, errorText, esc, icon, listState, patchList, qs, S, setAttr, setHtml, setText } from '../../shell';
import type { Columns, PaneDef, Project, ShellContext } from '../../shell';
import { appRow, offersHtml, paintOffers, shortCommit, size, sourceRow } from './rows';
import type { AppItem } from './rows';
import { hitsHtml } from './search';
import { paintArt } from './art';
import { Y } from './strings';
import type { FamilyApp, FamilyList, Rights, RightRow, SearchAll, Source, Sources, Verdict } from './types';

const F = S.family;
const FETCH_WAIT_MS = 30000;
const PULL_WAIT_MS = 900000;
const SEARCH_WAIT_MS = 60000;
const READ_WAIT_MS = 10000;
const JUST_NOW_MS = 120000;
const CONTEXT = 2;
const STATUS_ROWS = ['from', 'fetched', 'apps', 'pulled', 'clones'] as const;
const DETAIL_ROWS = ['repository', 'licence', 'release', 'folders', 'pulled', 'by', 'when', 'size'] as const;
const VERDICTS: Verdict[] = ['take', 'read', 'review'];

function render(el: HTMLElement, ctx: ShellContext): Columns {
  el.classList.add('fm');
  const cols = ctx.workspace.columns(el, {
    key: 'family',
    left: { tabs: [{ id: 'apps', title: Y.appsTab, count: true }] },
    centre: { tabs: [{ id: 'app', title: Y.appTab }, { id: 'search', title: Y.searchTab }] },
    right: { tabs: [{ id: 'rights', title: Y.rightsTab }, { id: 'sources', title: Y.sourcesTab, count: true }] },
  });
  cols.left!.acts.innerHTML = `<button class="btn sm ghost icon fam-fetch" type="button" title="${esc(F.fetch)}" aria-label="${esc(F.fetch)}" disabled>${icon('download')}</button>`;
  cols.left!.body('apps').innerHTML = `
    <div class="fam-apps">
      <label class="fam-filter"><span class="sr-only">${esc(F.filterLabel)}</span>${icon('search')}<input class="fam-filter-input" type="search" placeholder="${esc(F.filterPlaceholder)}" aria-label="${esc(F.filterLabel)}" autocomplete="off" spellcheck="false"><span class="fam-shown mono">${esc(F.shown(0, 0))}</span></label>
      <div class="list fam-list" data-state="loading" aria-busy="true">
        <ul class="list-rows fam-rows" aria-label="${esc(F.appsTitle)}"></ul>
        <div class="list-state"><span class="list-state-text">${esc(F.loading)}</span></div>
      </div>
    </div>`;
  cols.centre.body('app').innerHTML = `
    <div class="fam-centre">
      <p class="fam-lead">${esc(F.lead)}</p>
      <section class="fam-detail" aria-labelledby="fam-detail" data-empty>
        <div class="fam-detail-head"><span class="fam-detail-art"></span><div class="fam-detail-names"><h2 id="fam-detail" class="fam-detail-name">${esc(F.detailNone)}</h2><p class="fam-detail-summary muted">${esc(F.detailNoneText)}</p></div><span class="chip fam-detail-verdict">&nbsp;</span></div>
        ${offersHtml}
        <dl class="ws-kv fam-detail-kv">${DETAIL_ROWS.map((k) => `<dt>${esc(F.detail[k])}</dt><dd data-row="${k}" data-empty>${esc(S.common.none)}</dd>`).join('')}</dl>
        <p class="note fam-detail-note" data-tone="wait"><span class="note-glyph">${icon('review')}</span><span class="note-text">&nbsp;</span></p>
        <div class="btn-row">
          <button class="btn primary fam-pull" type="button" disabled>${icon('download')}<span class="fam-pull-label">${esc(F.pull)}</span></button>
          <button class="btn ghost fam-remove" type="button" disabled>${icon('close')}<span>${esc(F.remove)}</span></button>
        </div>
      </section>
    </div>`;
  cols.centre.body('search').innerHTML = `
    <div class="fam-centre fam-fill">
      <section class="fam-search" aria-labelledby="fam-search">
        <div class="fam-sec-head"><h2 id="fam-search">${esc(F.searchTitle)}</h2><span class="chip fam-search-count">${esc(F.searchIdle)}</span></div>
        <form class="fam-search-form" autocomplete="off">
          <input class="input mono fam-q" type="search" name="q" placeholder="${esc(F.searchPlaceholder)}" aria-label="${esc(F.searchLabel)}" spellcheck="false">
          <input class="input mono fam-glob" type="text" name="glob" placeholder="${esc(F.globPlaceholder)}" aria-label="${esc(F.globLabel)}" spellcheck="false">
          <select class="input fam-in" name="in" aria-label="${esc(F.inLabel)}"><option value="">${esc(F.inAll)}</option></select>
          <button class="btn fam-go" type="submit" disabled>${icon('search')}<span>${esc(F.search)}</span></button>
        </form>
        <div class="list fam-results" data-state="empty">
          <div class="fam-hits"></div>
          <div class="list-state"><span class="list-state-text">${esc(F.searchNone)}</span></div>
        </div>
      </section>
    </div>`;
  cols.right!.body('rights').innerHTML = `
    <section class="fam-rights" aria-labelledby="fam-rights">
      <div class="ws-group"><span id="fam-rights">${esc(F.rightsTitle)}</span></div>
      <div class="fam-counts">${VERDICTS.map((v) => `<span class="chip fam-count" data-verdict="${v}" title="${esc(F.verdictMeaning[v])}">${esc(F.countOf(v, 0))}</span>`).join('')}</div>
      <p class="fam-rights-lead">${esc(F.rightsNoProject)}</p>
      <p class="muted fam-rule">${esc(F.rule)}</p>
    </section>
    <section class="fam-status" aria-labelledby="fam-status">
      <div class="ws-group"><span id="fam-status">${esc(F.listTitle)}</span><span class="chip fam-from">${esc(F.from.loading)}</span></div>
      <dl class="ws-kv fam-kv">${STATUS_ROWS.map((k) => `<dt>${esc(F.rows[k])}</dt><dd data-row="${k}" data-empty>${esc(S.common.none)}</dd>`).join('')}</dl>
      <p class="note fam-note" data-tone="wait"><span class="note-glyph">${icon('wait')}</span><span class="note-text">${esc(F.loading)}</span></p>
    </section>`;
  cols.right!.body('sources').innerHTML = `
    <section class="fam-pulled-card" aria-labelledby="fam-pulled">
      <div class="ws-group"><span id="fam-pulled">${esc(F.pulledTitle)}</span><span class="chip fam-pulled-count">${esc(F.pulledCount(0))}</span></div>
      <p class="muted fam-root">${esc(F.pulledLead)}</p>
      <div class="list fam-src-list" data-state="loading" aria-busy="true">
        <ul class="list-rows fam-srcs" aria-label="${esc(F.pulledTitle)}"></ul>
        <div class="list-state"><span class="list-state-text">${esc(F.loading)}</span></div>
      </div>
    </section>`;
  const ask = document.createElement('div');
  ask.className = 'fam-ask-host';
  ask.innerHTML = `
      <dialog class="fam-ask" aria-labelledby="fam-ask-title">
        <form method="dialog" class="fam-ask-form">
          <h2 id="fam-ask-title" class="fam-ask-title"></h2>
          <p class="fam-ask-text"></p>
          <p class="muted fam-ask-where mono"></p>
          <div class="btn-row fam-ask-row">
            <button class="btn ghost" type="submit" value="no">${esc(F.cancel)}</button>
            <button class="btn primary fam-ask-yes" type="submit" value="yes"></button>
          </div>
        </form>
      </dialog>`;
  el.append(ask);
  return cols;
}

function mount(el: HTMLElement, ctx: ShellContext): () => void {
  const cols = render(el, ctx);
  const fetchBtn = qs<HTMLButtonElement>(el, '.fam-fetch');
  const list = qs(el, '.fam-list');
  const rows = qs(el, '.fam-rows');
  const srcList = qs(el, '.fam-src-list');
  const srcRows = qs(el, '.fam-srcs');
  const filter = qs<HTMLInputElement>(el, '.fam-filter-input');
  const detail = qs(el, '.fam-detail');
  const pullBtn = qs<HTMLButtonElement>(el, '.fam-pull');
  const removeBtn = qs<HTMLButtonElement>(el, '.fam-remove');
  const form = qs<HTMLFormElement>(el, '.fam-search-form');
  const query = qs<HTMLInputElement>(el, '.fam-q');
  const glob = qs<HTMLInputElement>(el, '.fam-glob');
  const within = qs<HTMLSelectElement>(el, '.fam-in');
  const goBtn = qs<HTMLButtonElement>(el, '.fam-go');
  const results = qs(el, '.fam-results');
  const hits = qs(el, '.fam-hits');
  const ask = qs<HTMLDialogElement>(el, '.fam-ask');

  let family: FamilyList | null = null;
  let held: Sources | null = null;
  let rights: Rights | null = null;
  let project: Project | null = null;
  let selected = '';
  let fetching = false;
  let searching = false;
  const pulling = new Set<string>();
  const listed: string[] = [];
  const notes = new Map<string, { tone: string; text: string }>();
  let familyToken = 0;
  let rightsToken = 0;
  let searchToken = 0;

  function row(key: string, value: string, root: HTMLElement = el, title?: string): void {
    const dd = qs(root, `[data-row="${key}"]`);
    setText(dd, value || S.common.none);
    setAttr(dd, 'data-empty', value ? null : '');
    setAttr(dd, 'title', title ?? (value || null));
  }

  function note(box: HTMLElement, tone: string, glyph: string, text: string): void {
    setAttr(box, 'data-tone', tone);
    setHtml(qs(box, '.note-glyph'), icon(glyph));
    setText(qs(box, '.note-text'), text || ' ');
  }

  function rightOf(id: string): RightRow | null {
    return rights?.apps.find((r) => r.app === id) ?? null;
  }

  function sourceOf(id: string): Source | null {
    return held?.sources.find((s) => s.app === id && s.present) ?? null;
  }

  function paintStatus(): void {
    const chip = qs(el, '.fam-from');
    const from = family ? family.from : 'loading';
    setText(chip, F.from[from]);
    setAttr(chip, 'data-tone', from === 'network' || from === 'cache' ? 'up' : from === 'none' && family?.reachable === false ? 'down' : null);
    const kv = qs(el, '.fam-kv');
    row('from', family?.url ?? '', kv);
    row('fetched', family?.fetched_at ? `${ago(family.fetched_at)} · ${new Date(family.fetched_at).toLocaleString()}` : '', kv);
    row('apps', family && family.from !== 'none' ? String(family.count) : '', kv);
    const pulled = held?.sources.filter((s) => s.present).length ?? 0;
    row('pulled', held ? F.pulledCount(pulled) : '', kv);
    row('clones', held?.clones ?? '', kv, held?.clones ? F.clonesTitle : F.clonesNone);
    const box = qs(el, '.fam-note');
    if (fetching) note(box, 'wait', 'wait', F.fetching);
    else if (!family) note(box, 'wait', 'wait', F.loading);
    else if (family.from === 'none') note(box, family.reachable === false ? 'down' : 'wait', family.reachable === false ? 'error' : 'download', family.reachable === false ? family.message : F.notFetched);
    else if (family.reachable === false) note(box, 'down', 'warn', family.message);
    else note(box, 'up', 'check', F.fetchedNote(family.from === 'network'));
    fetchBtn.disabled = fetching;
  }

  function paintRights(): void {
    for (const v of VERDICTS) setText(qs(el, `.fam-count[data-verdict="${v}"]`), F.countOf(v, rights?.counts[v] ?? 0));
    const lead = qs(el, '.fam-rights-lead');
    if (!project) setText(lead, F.rightsNoProject);
    else if (!rights) setText(lead, F.rightsLoading(project.name));
    else if (!rights.accepted) setText(lead, rights.note ?? '');
    else if (!family || family.from === 'none') setText(lead, F.rightsNoList(project.name, rights.licence));
    else setText(lead, F.rightsLead(project.name, rights.licence, rights.counts));
  }

  function shownApps(): FamilyApp[] {
    const words = filter.value.toLowerCase().split(/\s+/).filter(Boolean);
    const apps = family?.apps ?? [];
    if (!words.length) return apps;
    return apps.filter((a) => {
      const hay = [a.id, a.name, a.kind, a.summary, a.licence, rightOf(a.id)?.verdict ? F.verdict[rightOf(a.id)!.verdict] : ''].join(' ').toLowerCase();
      return words.every((w) => hay.includes(w));
    });
  }

  function paintApps(): void {
    const apps = shownApps();
    if (family?.apps.length && !family.apps.some((a) => a.id === selected)) {
      const named = family.apps.find((a) => (a.name ?? '').toLowerCase().replace(/[^a-z0-9]/g, '') === selected);
      selected = named ? named.id : family.apps[0].id;
    }
    cols.left?.count('apps', family ? family.apps.length : null);
    const items: AppItem[] = apps.map((app) => ({ app, right: rightOf(app.id), selected: app.id === selected }));
    patchList(rows, items, appRow);
    setText(qs(el, '.fam-shown'), F.shown(apps.length, family?.apps.length ?? 0));
    if (!family) listState(list, 'loading', F.loading);
    else if (!family.apps.length) listState(list, 'empty', family.from === 'none' ? F.listEmptyNone : F.listEmpty);
    else if (!apps.length) listState(list, 'empty', F.filterEmpty);
    else listState(list, 'ready');
  }

  function paintSources(): void {
    const fresh = (held?.sources.filter((s) => s.present) ?? []).sort((a, b) => (a.fetched_at ?? '').localeCompare(b.fetched_at ?? ''));
    for (const s of fresh) if (!listed.includes(s.app)) listed.push(s.app);
    const present = fresh.sort((a, b) => listed.indexOf(a.app) - listed.indexOf(b.app));
    patchList(srcRows, present, sourceRow);
    setText(qs(el, '.fam-pulled-count'), F.pulledCount(present.length));
    cols.right?.count('sources', held ? present.length : null);
    const root = qs(el, '.fam-root');
    setText(root, held ? F.pulledRoot(held.root) : F.pulledLead);
    setAttr(root, 'title', held?.root ?? null);
    if (!held) listState(srcList, 'loading', F.loading);
    else if (!present.length) listState(srcList, 'empty', F.pulledEmpty);
    else listState(srcList, 'ready');
    const want = within.value;
    const options = [`<option value="">${esc(F.inAll)}</option>`, ...present.map((s) => `<option value="${esc(s.app)}">${esc(s.name || s.app)}</option>`)].join('');
    setHtml(within, options);
    within.value = present.some((s) => s.app === want) ? want : '';
    goBtn.disabled = searching || !present.length;
  }

  function paintDetail(): void {
    const app = family?.apps.find((a) => a.id === selected) ?? null;
    setAttr(detail, 'data-empty', app ? null : '');
    paintArt(qs(detail, '.fam-detail-art'), app ? app.id : '', app?.name ?? '');
    setText(qs(detail, '.fam-detail-name'), app ? app.name || app.id : F.detailNone);
    setText(qs(detail, '.fam-detail-summary'), app ? app.summary || '' : F.detailNoneText);
    const right = app ? rightOf(app.id) : null;
    const chip = qs(detail, '.fam-detail-verdict');
    setText(chip, right ? F.verdict[right.verdict] : ' ');
    setAttr(chip, 'data-verdict', right?.verdict ?? null);
    if (app) paintOffers(detail, app.offers);
    else paintOffers(detail, { manifest: false, mcp: false, tools: null, skills: false, skill_count: null, dock: null, dock_tabs: null, extensions: null });
    const src = app ? sourceOf(app.id) : null;
    row('repository', app ? app.repository : '', detail);
    row('licence', app?.licence ?? '', detail);
    row('release', app?.release ? F.release(app.release.tag, app.release.published ? new Date(app.release.published).toLocaleDateString() : '') : '', detail);
    const folders = right?.folders ?? [];
    row('folders', folders.map((f) => `${f.path}/ ${f.licence} (${F.verdict[f.verdict]})`).join(', '), detail);
    row('pulled', src ? F.refAt(src.tag ?? '', shortCommit(src.commit)) : '', detail, src?.commit ?? undefined);
    row('by', src ? F.by(src.by, src.origin) : '', detail, src?.origin ?? undefined);
    row('when', src?.fetched_at ? new Date(src.fetched_at).toLocaleString() : '', detail);
    row('size', src ? F.files(src.files ?? 0, size(src.bytes)) : '', detail);
    const box = qs(detail, '.fam-detail-note');
    const said = app ? notes.get(app.id) : undefined;
    if (!app) note(box, 'wait', 'review', F.detailHint);
    else if (pulling.has(app.id)) note(box, 'wait', 'wait', F.pulling(app.name || app.id));
    else if (said) note(box, said.tone, said.tone === 'down' ? 'error' : 'check', said.text);
    else if (right) note(box, right.verdict === 'take' ? 'up' : right.verdict === 'read' ? 'wait' : 'down', right.verdict === 'take' ? 'check' : 'review', right.reason);
    else note(box, 'wait', 'review', project ? F.verdictNoneTitle : F.rightsNoProject);
    const busy = app ? pulling.has(app.id) : false;
    pullBtn.disabled = !app || busy || !app.release;
    setText(qs(pullBtn, '.fam-pull-label'), busy ? F.pullingShort : src ? F.pullAgain : F.pull);
    removeBtn.disabled = !app || !src || busy;
  }

  function paint(): void {
    paintStatus();
    paintRights();
    paintApps();
    paintSources();
    paintDetail();
  }

  async function loadFamily(refresh = false): Promise<void> {
    if (!refresh && fetching) return;
    const token = ++familyToken;
    try {
      const got = await ctx.engine.get<FamilyList>(refresh ? '/api/family?refresh=true' : '/api/family?cached=true', refresh ? FETCH_WAIT_MS : READ_WAIT_MS);
      if (token !== familyToken) return;
      const same = !refresh && family?.from === 'network' && got.from === 'cache' && got.fetched_at === family.fetched_at && Date.now() - Date.parse(got.fetched_at ?? '') < JUST_NOW_MS;
      family = same ? { ...got, from: 'network' } : got;
    } catch (err) {
      if (token !== familyToken) return;
      family = family ?? { url: '', from: 'none', reachable: false, message: errorText(err), fetched_at: null, count: 0, apps: [] };
      if (family.apps.length) family = { ...family, reachable: false, message: errorText(err) };
    }
  }

  async function loadSources(): Promise<void> {
    try {
      held = await ctx.engine.get<Sources>('/api/sources', READ_WAIT_MS);
    } catch {
      held = held ?? { root: '', clones: null, sources: [] };
    }
  }

  async function loadRights(): Promise<void> {
    const token = ++rightsToken;
    if (!project || !project.exists) {
      rights = null;
      return;
    }
    try {
      const got = await ctx.engine.get<Rights>(`/api/projects/${encodeURIComponent(project.id)}/family`, READ_WAIT_MS);
      if (token === rightsToken) rights = got;
    } catch {
      if (token === rightsToken) rights = null;
    }
  }

  async function reload(): Promise<void> {
    await Promise.all([loadFamily(), loadSources(), loadRights()]);
    paint();
  }

  function confirm(title: string, text: string, where: string, yes: string): Promise<boolean> {
    setText(qs(ask, '.fam-ask-title'), title);
    setText(qs(ask, '.fam-ask-text'), text);
    setText(qs(ask, '.fam-ask-where'), where || ' ');
    setText(qs(ask, '.fam-ask-yes'), yes);
    ask.returnValue = '';
    return new Promise((done) => {
      ask.addEventListener('close', () => done(ask.returnValue === 'yes'), { once: true });
      ask.showModal();
      qs<HTMLButtonElement>(ask, '.fam-ask-yes').focus();
    });
  }

  fetchBtn.addEventListener('click', async () => {
    const ok = await confirm(F.askFetchTitle, F.askFetch, family?.url || '', F.fetch);
    if (!ok) return;
    fetching = true;
    paintStatus();
    await loadFamily(true);
    fetching = false;
    await Promise.all([loadSources(), loadRights()]);
    paint();
    fetchBtn.focus();
  });

  rows.addEventListener('click', (ev) => {
    const li = (ev.target as HTMLElement).closest<HTMLElement>('.fam-row');
    if (!li?.dataset.key) return;
    selected = li.dataset.key;
    if (cols.centre.selected() !== 'app') cols.centre.select('app');
    paintApps();
    paintDetail();
  });

  rows.addEventListener('keydown', (ev) => {
    if (ev.key !== 'ArrowDown' && ev.key !== 'ArrowUp') return;
    const li = (ev.target as HTMLElement).closest<HTMLElement>('.fam-row');
    const next = (ev.key === 'ArrowDown' ? li?.nextElementSibling : li?.previousElementSibling) as HTMLElement | null;
    const btn = next?.querySelector<HTMLButtonElement>('.fam-row-main');
    if (!btn) return;
    ev.preventDefault();
    btn.focus();
    btn.click();
  });

  filter.addEventListener('input', () => paintApps());

  hits.addEventListener('click', (ev) => {
    const btn = (ev.target as HTMLElement).closest<HTMLButtonElement>('.fam-hit-borrow');
    if (!btn?.dataset.app || !btn.dataset.path) return;
    ctx.openPane('spec', { borrow: { app: btn.dataset.app, path: btn.dataset.path } });
  });

  pullBtn.addEventListener('click', async () => {
    const app = family?.apps.find((a) => a.id === selected);
    if (!app?.release) return;
    const fromClone = held?.clones ? F.askPullClone(held.clones) : '';
    const ok = await confirm(F.askPullTitle(app.name || app.id), F.askPull(app.release.tag, app.repository) + fromClone, held?.root ?? '', F.pull);
    if (!ok) return;
    pulling.add(app.id);
    notes.delete(app.id);
    paintDetail();
    try {
      const got = await ctx.engine.post<{ fetched: boolean; source: Source }>(`/api/sources/${encodeURIComponent(app.id)}`, undefined, PULL_WAIT_MS);
      notes.set(app.id, { tone: 'up', text: got.fetched ? F.pulled(got.source.tag ?? '', shortCommit(got.source.commit)) : F.already(got.source.tag ?? '') });
    } catch (err) {
      notes.set(app.id, { tone: 'down', text: errorText(err) });
    }
    pulling.delete(app.id);
    await Promise.all([loadFamily(), loadSources(), loadRights()]);
    paint();
  });

  removeBtn.addEventListener('click', async () => {
    const app = family?.apps.find((a) => a.id === selected);
    const src = app ? sourceOf(app.id) : null;
    if (!app || !src) return;
    const ok = await confirm(F.askRemoveTitle(app.name || app.id), F.askRemove, src.path, F.remove);
    if (!ok) return;
    try {
      await ctx.engine.del<unknown>(`/api/sources/${encodeURIComponent(app.id)}`);
      notes.set(app.id, { tone: 'up', text: F.removed });
    } catch (err) {
      notes.set(app.id, { tone: 'down', text: errorText(err) });
    }
    await Promise.all([loadFamily(), loadSources(), loadRights()]);
    paint();
  });

  form.addEventListener('submit', async (ev) => {
    ev.preventDefault();
    const q = query.value.trim();
    if (!q || searching) return;
    const token = ++searchToken;
    searching = true;
    goBtn.disabled = true;
    listState(results, 'loading', F.searching(q));
    setText(qs(el, '.fam-search-count'), F.searchingShort);
    const params = new URLSearchParams({ query: q, context: String(CONTEXT) });
    if (glob.value.trim()) params.set('glob', glob.value.trim());
    if (within.value) params.set('apps', within.value);
    try {
      const got = await ctx.engine.get<SearchAll>(`/api/source-search?${params}`, SEARCH_WAIT_MS);
      if (token !== searchToken) return;
      setHtml(hits, hitsHtml(got.files, (id) => rightOf(id)?.verdict ?? null));
      hits.scrollTop = 0;
      results.scrollTop = 0;
      setText(qs(el, '.fam-search-count'), F.found(got.match_count, got.files.length, got.truncated));
      if (got.files.length) listState(results, 'ready');
      else listState(results, 'empty', F.searchEmpty(q, got.files_searched));
    } catch (err) {
      if (token !== searchToken) return;
      setHtml(hits, '');
      setText(qs(el, '.fam-search-count'), F.searchFailed);
      listState(results, 'error', errorText(err));
    } finally {
      if (token === searchToken) {
        searching = false;
        goBtn.disabled = !(held?.sources.some((s) => s.present) ?? false);
      }
    }
  });

  const offProjects = ctx.projects.watch((s) => {
    const next = s.list.find((p) => p.id === s.currentId) ?? null;
    const changed = (next?.id ?? '') !== (project?.id ?? '') || next?.licence !== project?.licence || next?.exists !== project?.exists;
    project = next;
    if (!changed) return;
    rights = null;
    paintRights();
    void loadRights().then(paint);
  });
  const offEngine = ctx.engine.watch((s) => {
    if (s.state === 'up' && !family) void reload();
  });
  const offLive = [
    ctx.live.on(ctx.live.opened, () => void reload()),
    ctx.live.on('family', () => void reload()),
    ctx.live.on('source', (ev) => {
      if (ev.name !== 'source.pulling') void reload();
    }),
  ];

  const offOpen = ctx.onOpen('family', (args) => {
    if (typeof args.app !== 'string') return;
    const want = args.app;
    const app = family?.apps.find((a) => a.id === want || (a.name ?? '').toLowerCase().replace(/[^a-z0-9]/g, '') === want);
    selected = app ? app.id : want;
    if (cols.centre.selected() !== 'app') cols.centre.select('app');
    paintApps();
    paintDetail();
    rows.querySelector<HTMLElement>(`.fam-row[data-key="${CSS.escape(selected)}"]`)?.scrollIntoView({ block: 'nearest' });
  });

  paint();
  return () => {
    offProjects();
    offEngine();
    offOpen();
    for (const off of offLive) off();
  };
}

export const pane: PaneDef = { id: 'family', title: 'Family', icon: 'family', order: 30, group: 'steps', place: 'step', mount };
