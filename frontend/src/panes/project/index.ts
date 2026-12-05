import './project.css';
import './overview.css';
import { ago, errorText, esc, icon, listState, qs, setAttr, setHtml, setText, S, watchContract } from '../../shell';
import type { CheckRun, Columns, PaneDef, Panel, Project, ShellContext } from '../../shell';
import { O, briefHtml, fixesHtml, mountOverviewParts } from './overview';
import { FileTree } from './tree';
import type { Entry } from './tree';
import { Viewer } from './viewer';
import { mountIconCard } from './icon';
import { clausesHtml, paintClauses } from './clauses';
import { gateHtml, gateOf, paintGate } from '../build/gate';
import { Late } from '../../shell/late';
import { pathLead } from '../../guide';

const P = S.project;
const TREE_WAIT_MS = 10000;
const FILE_WAIT_MS = 10000;

const ROWS = ['name', 'id', 'path', 'version', 'identifier', 'ports', 'licence', 'kind', 'opened'] as const;
const LABELS: Record<(typeof ROWS)[number], string> = { ...P.rows, ...S.build.facts };

type Facts = Project & { identifier?: string | null; ports?: { window: number | null; preview: number | null; engine: number | null } | null };

function render(el: HTMLElement, ctx: ShellContext): Columns {
  const cols = ctx.workspace.columns(el, {
    key: 'overview',
    left: { tabs: [{ id: 'files', title: O.files }, { id: 'brief', title: O.brief }] },
    centre: {},
    right: { tabs: [{ id: 'project', title: O.project }, { id: 'check', title: O.check }] },
  });
  el.classList.add('project');
  const left = cols.left as Panel;
  const right = cols.right as Panel;
  left.acts.innerHTML = `
    <button class="ibtn bare" type="button" data-act="agent" title="${esc(P.agentTitle)}" aria-label="${esc(P.agent)}" disabled>${icon('terminal')}</button>
    <button class="ibtn bare" type="button" data-act="refresh" title="${esc(O.refresh)}" aria-label="${esc(O.refresh)}">${icon('undo')}</button>`;
  left.body('files').innerHTML = `
    <div class="list project-tree-box" data-state="empty">
      <div class="project-tree" role="tree" aria-label="${esc(P.treeLabel)}"></div>
      <p class="muted project-tree-more" hidden></p>
      <div class="list-state"><span class="list-state-text">${esc(P.treeNone)}</span></div>
    </div>`;
  left.body('brief').innerHTML = briefHtml();
  cols.centre.body().innerHTML = '<div class="viewer"></div>';
  right.body('project').innerHTML = `
    <header class="ov-head">
      <div class="ov-head-text"><b class="project-title">${esc(P.noneTitle)}</b><small class="project-lead">${esc(P.noneLead)}</small></div>
      <span class="chip project-version" data-empty>&nbsp;</span>
    </header>
    <section class="project-identity" aria-label="${esc(P.title)}">
      <dl class="kv project-kv">${ROWS.map((key) => `<dt>${esc(LABELS[key])}</dt><dd data-row="${key}" data-empty>${esc(S.common.none)}</dd>`).join('')}</dl>
      <div class="note project-made" data-tone="wait" hidden><span class="note-glyph">${icon('review')}</span><ul class="note-text"></ul></div>
    </section>
    ${fixesHtml()}`;
  right.body('check').innerHTML = `
    <section class="project-contract" aria-label="${esc(P.contract)}">
      <div class="ov-check-acts">
        <button class="btn sm" type="button" data-act="check">${icon('play')}<span>${esc(P.runCheck)}</span></button>
        <button class="btn sm ghost" type="button" data-act="open-check">${esc(P.openCheck)}</button>
      </div>
      ${gateHtml('build', S.build.toBuild)}
      <p class="project-summary">${esc(P.summaryNone)}</p>
      <div class="clauses">${clausesHtml()}</div>
    </section>`;
  return cols;
}

function mount(el: HTMLElement, ctx: ShellContext): () => void {
  const cols = render(el, ctx);
  mountIconCard(el, ctx);
  const treeBox = qs(el, '.project-tree-box');
  const tree = new FileTree(qs(el, '.project-tree'), (path) => void openFile(path, 0));
  const viewer = new Viewer(qs(el, '.viewer'));
  const clauses = qs(el, '.clauses');
  const summary = qs(el, '.project-summary');
  const checkBtn = qs<HTMLButtonElement>(el, '[data-act="check"]');
  const refreshBtn = qs<HTMLButtonElement>(el, '[data-act="refresh"]');
  const agentBtn = qs<HTMLButtonElement>(el, '[data-act="agent"]');
  let shown: Project | null = null;
  let treeToken = 0;
  let fileToken = 0;
  let treeReady = false;
  let pending: { path: string; line: number } | null = null;

  function gateFor(p: Project | null, run: CheckRun | null): void {
    paintGate(qs(el, '.gate'), p && !p.exists ? { tone: 'down', glyph: 'warn', text: P.missing, passes: false } : p ? gateOf(run) : { tone: 'wait', glyph: 'review', text: P.noneLead, passes: false });
    qs<HTMLButtonElement>(el, '.gate-act').disabled = !p || !p.exists;
  }

  function identity(p: Facts | null): void {
    setText(qs(el, '.project-title'), p ? p.name : P.noneTitle);
    const lead = qs(el, '.project-lead');
    setText(lead, p ? p.path : P.noneLead);
    setAttr(lead, 'title', p ? p.path : P.noneLead);
    const chip = qs(el, '.project-version');
    setText(chip, p?.version || ' ');
    setAttr(chip, 'data-empty', p?.version ? null : '');
    const values: Record<string, string> = p
      ? {
          name: p.name,
          id: p.id,
          path: p.path,
          version: p.version ?? '',
          identifier: p.identifier ?? '',
          ports: p.ports ? S.build.ports(p.ports.window, p.ports.preview, p.ports.engine) : '',
          licence: p.licence ?? '',
          kind: p.kind ?? '',
          opened: p.opened_at ? ago(p.opened_at) : '',
        }
      : {};
    for (const key of ROWS) {
      const dd = qs(el, `[data-row="${key}"]`);
      const v = values[key] ?? '';
      setText(dd, v || S.common.none);
      setAttr(dd, 'data-empty', v ? null : '');
      setAttr(dd, 'title', v || null);
    }
    gateFor(p, p ? ctx.checks.last(p.id) : null);
    checkBtn.disabled = !p || !p.exists;
    setAttr(checkBtn, 'aria-disabled', p && ctx.checks.last(p.id).state === 'running' ? 'true' : null);
    refreshBtn.disabled = !p || !p.exists;
    agentBtn.disabled = !p || !p.exists;
  }

  async function loadTree(p: Project, keep = false): Promise<void> {
    const token = ++treeToken;
    treeReady = false;
    if (keep && treeBox.dataset.state === 'ready') setAttr(treeBox, 'aria-busy', 'true');
    else listState(treeBox, 'loading', P.treeLoading);
    try {
      const raw = await ctx.engine.get<{ entries?: Entry[]; truncated?: boolean }>(`/api/projects/${encodeURIComponent(p.id)}/tree`, TREE_WAIT_MS);
      if (token !== treeToken) return;
      const entries = Array.isArray(raw?.entries) ? raw.entries : [];
      tree.set(entries);
      const more = qs(el, '.project-tree-more');
      setText(more, raw?.truncated === true ? P.treeMore(entries.length) : '');
      if (more.hidden !== (raw?.truncated !== true)) more.hidden = raw?.truncated !== true;
      treeReady = true;
      listState(treeBox, entries.length ? 'ready' : 'empty', entries.length ? '' : P.treeEmpty);
      if (pending) {
        const go = pending;
        pending = null;
        reveal(go.path, go.line);
      }
    } catch (err) {
      if (token !== treeToken) return;
      listState(treeBox, 'error', errorText(err));
    }
  }

  async function openFile(path: string, line: number, focus = false): Promise<void> {
    if (!shown) return;
    const id = shown.id;
    const token = ++fileToken;
    viewer.loading(path);
    try {
      const raw = await ctx.engine.get<{ path?: string; text?: string; truncated?: boolean }>(
        `/api/projects/${encodeURIComponent(id)}/file?path=${encodeURIComponent(path)}`,
        FILE_WAIT_MS,
      );
      if (token !== fileToken) return;
      if (typeof raw?.text === 'string') viewer.show(raw.path ?? path, raw.text, raw.truncated === true, line);
      else viewer.error(path, P.fileLate);
    } catch (err) {
      if (token !== fileToken) return;
      viewer.error(path, errorText(err));
    }
    if (focus) viewer.focus();
  }

  function reveal(path: string, line: number): void {
    if (!treeReady) {
      pending = { path, line };
      return;
    }
    if (tree.has(path)) tree.reveal(path);
    void openFile(path, line, true);
  }

  const late = new Late(() => {
    if (shown) paintCheck(ctx.checks.last(shown.id));
  });
  function paintCheck(given: CheckRun | null): void {
    const busy = given?.state === 'running';
    const says = late.show(busy);
    const run: CheckRun | null = !given || busy === says ? given : { ...given, state: says ? 'running' : given.report ? 'done' : 'idle' };
    const report = run?.report ?? null;
    paintClauses(clauses, report);
    gateFor(shown, run);
    const running = run?.state === 'running';
    checkBtn.disabled = !shown || !shown.exists;
    setAttr(checkBtn, 'aria-disabled', busy ? 'true' : null);
    if (running) setText(summary, P.states.running);
    else if (run?.state === 'error') setText(summary, run.error);
    else if (report) setText(summary, P.summary(report.counts.must_failed, report.counts.should_failed, report.counts.review));
    else setText(summary, P.summaryNone);
  }

  function show(p: Project | null): void {
    const changed = (p?.id ?? '') !== (shown?.id ?? '');
    shown = p;
    identity(p);
    const made = p ? ctx.projects.notes(p.id) : [];
    const box = qs(el, '.project-made');
    const list = qs(box, '.note-text');
    if (list.dataset.for !== (p?.id ?? '') || list.childElementCount !== made.length) {
      list.dataset.for = p?.id ?? '';
      list.replaceChildren(...made.map((n) => Object.assign(document.createElement('li'), { textContent: n })));
    }
    setAttr(box, 'hidden', made.length ? null : '');
    if (!changed) return;
    treeToken++;
    fileToken++;
    tree.clear();
    qs(el, '.project-tree-more').hidden = true;
    viewer.empty();
    treeReady = false;
    if (p && p.exists) void loadTree(p);
    else listState(treeBox, 'empty', p ? P.missing : P.treeNone);
    paintCheck(p ? ctx.checks.last(p.id) : null);
    if (p && p.exists) void ctx.checks.load(p.id);
  }

  refreshBtn.addEventListener('click', () => {
    if (shown) void loadTree(shown, true);
  });
  agentBtn.addEventListener('click', () => {
    if (shown) void ctx.dock.claude();
  });
  checkBtn.addEventListener('click', () => {
    if (shown) void ctx.checks.run(shown.id);
  });
  qs(el, '[data-act="open-check"]').addEventListener('click', () => ctx.openPane('check'));
  qs(el, '.gate-act').addEventListener('click', () => ctx.openPane('build'));

  const offProjects = ctx.projects.watch((s) => show(s.list.find((p) => p.id === s.currentId) ?? null));
  const offChecks = ctx.checks.watch((run) => {
    if (shown && run.id === shown.id) paintCheck(run);
  });
  const offContract = watchContract(() => {
    setHtml(clauses, clausesHtml());
    paintCheck(shown ? ctx.checks.last(shown.id) : null);
  });
  const offOpen = ctx.onOpen('project', (args) => {
    const path = typeof args.path === 'string' ? args.path : '';
    const line = typeof args.line === 'number' ? args.line : 0;
    if (!path) return;
    cols.left?.select('files');
    reveal(path, line);
  });

  const offGuide = mountOverviewParts(el, ctx);
  const offPath = pathLead(qs(el, '.project-lead'));
  return () => {
    offProjects();
    offChecks();
    offContract();
    offOpen();
    offGuide();
    offPath();
  };
}

export const pane: PaneDef = { id: 'project', title: 'Overview', icon: 'project', order: 20, place: 'step', mount };
