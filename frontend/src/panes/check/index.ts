import './ck.css';
import { errorText, esc, icon, qs, S, setAttr, setHtml, setText, watchContract } from '../../shell';
import type { CheckRun, Columns, ContractReport, PaneDef, Project, ShellContext } from '../../shell';
import { paintFindings, paintSections, rowsOf, sectionsHtml, where } from './rows';
import type { Row } from './rows';
import { K } from './strings';
import { gateHtml, gateOf, paintGate } from '../build/gate';
import { Late } from '../../shell/late';
import { guide, handStage } from '../../guide';
import { watchGuide } from '../../guide/store';
import { G } from '../../guide/strings';

const C = S.check;
const ROWS = ['contract', 'app', 'version', 'checked', 'when'] as const;
const TILES = ['must', 'should', 'review'] as const;

function render(el: HTMLElement, ctx: ShellContext): Columns {
  el.classList.add('ck');
  const cols = ctx.workspace.columns(el, {
    key: 'check',
    left: { tabs: [{ id: 'findings', title: K.findingsTab, count: true }] },
    centre: { title: K.detailTitle },
    right: { tabs: [{ id: 'contract', title: K.contractTab }] },
  });
  cols.left!.body('findings').innerHTML = `
    <div class="list ck-list" data-state="empty">
      <ul class="ck-rows" aria-label="${esc(C.findings)}"></ul>
      <div class="list-state"><span class="list-state-text">${esc(K.listNone)}</span></div>
    </div>`;
  cols.centre.acts.innerHTML = `<button class="btn sm ghost check-fix" type="button" title="${esc(C.fixTitle)}" disabled>${icon('terminal')}<span>${esc(C.fix)}</span></button>`;
  cols.centre.body().innerHTML = `
    <div class="ck-detail" data-empty>
      <p class="sr-only check-lead">${esc(C.noProject)}</p>
      <div class="ck-d-head">
        <span class="ck-d-level" data-level="">&nbsp;</span>
        <span class="ck-d-clause mono">&nbsp;</span>
      </div>
      <h2 class="ck-d-rule">${esc(K.detailTitle)}</h2>
      <p class="ck-d-message">${esc(K.pickNone)}</p>
      <dl class="ws-kv ck-d-kv">
        <dt>${esc(K.where)}</dt><dd class="ck-d-where-row"><button class="ck-d-where mono" type="button" disabled>&nbsp;</button></dd>
        <dt>${esc(C.whyRows.text)}</dt><dd class="ck-d-text">&nbsp;</dd>
        <dt>${esc(C.whyRows.looked)}</dt><dd class="ck-d-looked">&nbsp;</dd>
        <dt>${esc(C.whyRows.change)}</dt><dd class="ck-d-change">&nbsp;</dd>
      </dl>
      <div class="ck-d-acts"><button class="btn ck-d-open" type="button" disabled>${icon('file')}<span>${esc(K.open)}</span></button></div>
    </div>`;
  cols.right!.body('contract').innerHTML = `
    <section class="ck-last" aria-labelledby="ck-last-title">
      <div class="ws-group"><span id="ck-last-title">${esc(K.lastCheck)}</span><span class="chip check-status">${esc(C.status.idle)}</span></div>
      <dl class="ck-tiles">${TILES.map((k) => `<div class="ck-tile" data-tile="${k}"><dd data-row="${k}" data-empty>0</dd><dt>${esc(K.tiles[k])}</dt></div>`).join('')}</dl>
      <dl class="ws-kv check-kv">${ROWS.map((k) => `<dt>${esc(C.rows[k])}</dt><dd data-row="${k}" data-empty>${esc(S.common.none)}</dd>`).join('')}</dl>
      <p class="note check-note" data-tone="wait"><span class="note-glyph">${icon('wait')}</span><span class="note-text">${esc(C.idleNote)}</span></p>
      <div class="ck-run-row"><button class="btn primary check-run" type="button" disabled>${icon('play')}<span class="check-run-label">${esc(C.run)}</span></button></div>
      <div class="ck-gate">${gateHtml('build', S.build.toBuild)}</div>
    </section>
    <section class="ck-reads" aria-labelledby="ck-reads-title">
      <div class="ws-group"><span id="ck-reads-title">${esc(K.reads)}</span></div>
      <ol class="check-sections">${sectionsHtml()}</ol>
    </section>`;
  return cols;
}

function mount(el: HTMLElement, ctx: ShellContext): () => void {
  const cols = render(el, ctx);
  const runBtn = qs<HTMLButtonElement>(el, '.check-run');
  const fixBtn = qs<HTMLButtonElement>(el, '.check-fix');
  const sections = qs(el, '.check-sections');
  const findings = qs(el, '.ck-list');
  const detail = qs(el, '.ck-detail');
  const whereBtn = qs<HTMLButtonElement>(el, '.ck-d-where');
  const openBtn = qs<HTMLButtonElement>(el, '.ck-d-open');
  const gate = qs(el, '.gate');
  const gateBtn = qs<HTMLButtonElement>(gate, '.gate-act');
  let shown: Project | null = null;
  let rows: Row[] = [];
  let selected = '';
  let wanted: { clause?: string; file?: string; line?: number } | null = null;

  function paintDetail(): void {
    const r = rows.find((x) => x.key === selected) ?? null;
    setAttr(detail, 'data-empty', r ? null : '');
    const level = qs(detail, '.ck-d-level');
    const blank = ' ';
    setText(level, r ? K.groups[r.level] : blank);
    setAttr(level, 'data-level', r?.level ?? '');
    setText(qs(detail, '.ck-d-clause'), r ? r.clause : blank);
    setText(qs(detail, '.ck-d-rule'), r ? r.rule : K.detailTitle);
    setAttr(qs(detail, '.ck-d-rule'), 'title', r ? r.rule : null);
    setText(qs(detail, '.ck-d-message'), r ? r.message : rows.length ? K.pick : K.pickNone);
    const at = r ? where(r) : '';
    setText(whereBtn, at || blank);
    setAttr(whereBtn, 'title', r?.file ? C.openAt(r.file, r.line) : null);
    whereBtn.disabled = !r?.file;
    openBtn.disabled = !r?.file;
    setAttr(openBtn, 'title', r?.file ? C.openAt(r.file, r.line) : null);
    const told = r && r.level !== 'REVIEW' ? (r.explain ?? null) : null;
    setText(qs(detail, '.ck-d-text'), told?.text || (r ? K.noExplain : blank));
    setText(qs(detail, '.ck-d-looked'), told?.looked_at || blank);
    setText(qs(detail, '.ck-d-change'), told?.change || blank);
    for (const dd of Array.from(detail.querySelectorAll<HTMLElement>('.ck-d-kv dd, .ck-d-message'))) dd.scrollTop = 0;
  }

  function paintList(report: ContractReport | null): void {
    rows = report ? rowsOf(report) : [];
    if (wanted && rows.length) {
      const w = wanted;
      const hit = rows.find((r) => r.clause === w.clause && (!w.file || r.file === w.file) && (!w.line || r.line === w.line)) ?? rows.find((r) => r.clause === w.clause);
      if (hit) selected = hit.key;
      wanted = null;
    }
    if (!rows.some((r) => r.key === selected)) selected = rows[0]?.key ?? '';
    paintFindings(findings, report, rows, selected, !shown);
    paintSections(sections, rows, report);
    cols.left?.count('findings', report ? rows.length : null);
    paintDetail();
  }

  function openAt(r: Row | undefined): void {
    if (r?.file) ctx.openPane('project', { path: r.file, line: r.line ?? 0 });
  }

  function row(key: (typeof ROWS)[number] | (typeof TILES)[number], value: string): void {
    const dd = qs(el, `[data-row="${key}"]`);
    setText(dd, value || ((TILES as readonly string[]).includes(key) ? '0' : S.common.none));
    setAttr(dd, 'data-empty', value ? null : '');
  }

  function note(tone: string, glyph: string, text: string): void {
    const box = qs(el, '.check-note');
    setAttr(box, 'data-tone', tone);
    setHtml(qs(box, '.note-glyph'), icon(glyph));
    setText(qs(box, '.note-text'), text);
  }

  const late = new Late(() => {
    if (shown) paint(ctx.checks.last(shown.id));
  });
  function paint(given: CheckRun | null): void {
    const busy = given?.state === 'running';
    const says = late.show(busy);
    const run: CheckRun | null = !given || busy === says ? given : { ...given, state: says ? 'running' : given.report ? 'done' : 'idle' };
    const running = run?.state === 'running';
    runBtn.disabled = !shown || !shown.exists;
    setAttr(runBtn, 'aria-disabled', busy ? 'true' : null);
    setText(qs(el, '.check-run-label'), running ? C.running : C.run);
    const report = run?.report ?? null;
    const chip = qs(el, '.check-status');
    const status = running ? 'running' : run?.state === 'error' ? 'error' : report ? (report.ok ? 'pass' : 'fail') : 'idle';
    setText(chip, C.status[status]);
    setAttr(chip, 'data-tone', { idle: null, running: 'wait', pass: 'up', fail: 'down', error: 'down' }[status]);
    row('contract', report ? C.contractVersion(report.contract) : '');
    row('app', report?.app ?? '');
    row('version', report?.version ?? '');
    row('checked', report ? String(report.counts.checked) : '');
    row('must', report ? String(report.counts.must_failed) : '');
    row('should', report ? String(report.counts.should_failed) : '');
    row('review', report ? String(report.counts.review) : '');
    row('when', report && run?.at ? new Date(run.at).toLocaleTimeString() : '');
    if (shown && !shown.exists) note('down', 'warn', S.project.missing);
    else if (run?.state === 'error') note('down', 'error', run.error);
    else if (running) note('wait', 'wait', C.running);
    else if (!report) note('wait', 'wait', C.idleNote);
    else if (report.ok) note('up', 'check', C.passNote);
    else note('down', 'error', K.failNote);
    paintList(report);
    fixBtn.disabled = running || !report || report.ok || !shown || !shown.exists;
    paintGate(gate, shown ? gateOf(run) : { tone: 'wait', glyph: 'review', text: C.noProject, passes: false });
    gateBtn.disabled = !shown || !shown.exists;
  }

  function show(p: Project | null): void {
    const changed = (p?.id ?? '') !== (shown?.id ?? '');
    shown = p;
    const lead = qs(el, '.check-lead');
    setText(lead, p ? C.lead(p.name) : C.noProject);
    setAttr(lead, 'title', lead.textContent || null);
    paint(p ? ctx.checks.last(p.id) : null);
    if (changed && p && p.exists) void ctx.checks.load(p.id);
  }

  gateBtn.addEventListener('click', () => ctx.openPane('build'));

  runBtn.addEventListener('click', () => {
    if (shown) void ctx.checks.run(shown.id);
  });
  fixBtn.addEventListener('click', () => {
    if (!shown) return;
    fixBtn.disabled = true;
    void handStage(ctx, shown.id, { stage: 'check_failed' })
      .catch((err) => note('down', 'error', errorText(err)))
      .finally(() => paint(shown ? ctx.checks.last(shown.id) : null));
  });
  const fixLabel = (): void => {
    const label = G.hand.check_failed(G.programs[guide.agent]);
    setText(qs(fixBtn, 'span'), label);
    setAttr(fixBtn, 'title', label);
  };
  fixLabel();

  function choose(key: string, focus = false): void {
    if (!key || key === selected) return;
    selected = key;
    for (const li of Array.from(findings.querySelectorAll<HTMLElement>('.ck-row'))) {
      const on = li.dataset.row === key;
      setAttr(li, 'aria-selected', on ? 'true' : 'false');
      setAttr(qs(li, '.ck-row-main'), 'aria-pressed', on ? 'true' : 'false');
      if (on && focus) qs<HTMLButtonElement>(li, '.ck-row-main').focus();
    }
    paintDetail();
  }

  findings.addEventListener('click', (ev) => {
    const li = (ev.target as HTMLElement).closest<HTMLElement>('.ck-row');
    if (li?.dataset.row) choose(li.dataset.row);
  });
  findings.addEventListener('dblclick', (ev) => {
    const li = (ev.target as HTMLElement).closest<HTMLElement>('.ck-row');
    openAt(rows.find((r) => r.key === li?.dataset.row));
  });
  findings.addEventListener('keydown', (ev) => {
    if (ev.key !== 'ArrowDown' && ev.key !== 'ArrowUp') return;
    const at = rows.findIndex((r) => r.key === selected);
    const next = rows[Math.min(rows.length - 1, Math.max(0, at + (ev.key === 'ArrowDown' ? 1 : -1)))];
    if (!next) return;
    ev.preventDefault();
    choose(next.key, true);
  });
  whereBtn.addEventListener('click', () => openAt(rows.find((r) => r.key === selected)));
  openBtn.addEventListener('click', () => openAt(rows.find((r) => r.key === selected)));

  const offProjects = ctx.projects.watch((s) => show(s.list.find((p) => p.id === s.currentId) ?? null));
  const offChecks = ctx.checks.watch((run) => {
    if (shown && run.id === shown.id) paint(run);
  });
  const offOpen = ctx.onOpen('check', (args) => {
    if (args.run === true && shown) void ctx.checks.run(shown.id);
    if (typeof args.clause === 'string') {
      wanted = { clause: args.clause, file: typeof args.file === 'string' ? args.file : undefined, line: typeof args.line === 'number' ? args.line : undefined };
      paintList(shown ? (ctx.checks.last(shown.id).report ?? null) : null);
    }
  });
  const offContract = watchContract(() => {
    setHtml(sections, sectionsHtml());
    paintSections(sections, rows, shown ? (ctx.checks.last(shown.id).report ?? null) : null);
  });

  const offAgent = watchGuide(ctx, fixLabel);
  return () => {
    offProjects();
    offChecks();
    offOpen();
    offContract();
    offAgent();
  };
}

export const pane: PaneDef = { id: 'check', title: 'Check', icon: 'contract', order: 40, group: 'steps', place: 'step', mount };
