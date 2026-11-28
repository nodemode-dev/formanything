import './check.css';
import { esc, icon, qs, S, setAttr, setHtml, setText, watchContract } from '../../shell';
import type { CheckRun, PaneDef, Project, ShellContext } from '../../shell';
import { paintSections, sectionsHtml } from './findings';
import { gateHtml, gateOf, paintGate } from '../build/gate';
import { Late } from '../../shell/late';

const C = S.check;
const ROWS = ['contract', 'app', 'version', 'checked', 'must', 'should', 'review', 'when'] as const;
const FIX_MAX = 20;

function render(el: HTMLElement): void {
  el.innerHTML = `
    <div class="pane-page wide check">
      <header class="pane-head">
        <span class="pane-head-icon">${icon('contract')}</span>
        <div class="pane-head-text"><h1>${esc(C.title)}</h1><p class="muted check-lead">${esc(C.noProject)}</p></div>
        <button class="btn primary lg check-run" type="button" disabled>${icon('play')}<span class="check-run-label">${esc(C.run)}</span></button>
      </header>
      <section class="card check-summary" aria-labelledby="check-summary">
        <div class="card-head">${icon('shield')}<h2 id="check-summary">${esc(C.result)}</h2>
          <button class="btn ghost check-fix" type="button" title="${esc(C.fixTitle)}" disabled>${icon('terminal')}<span>${esc(C.fix)}</span></button>
          <span class="chip check-status">${esc(C.status.idle)}</span></div>
        <dl class="kv check-kv">${ROWS.map((k) => `<dt>${esc(C.rows[k])}</dt><dd data-row="${k}" data-empty>${esc(S.common.none)}</dd>`).join('')}</dl>
        <p class="note check-note" data-tone="wait"><span class="note-glyph">${icon('wait')}</span><span class="note-text">${esc(C.idleNote)}</span></p>
        ${gateHtml('build', S.build.toBuild)}
      </section>
      <section class="card check-findings" aria-labelledby="check-findings">
        <div class="card-head">${icon('review')}<h2 id="check-findings">${esc(C.findings)}</h2><span class="chip check-findings-count">${esc(C.findingsNone)}</span></div>
        <ul class="check-rows"></ul>
      </section>
      <section class="card check-index" aria-labelledby="check-index">
        <div class="card-head">${icon('contract')}<h2 id="check-index">${esc(C.sections)}</h2></div>
        <ol class="check-sections">${sectionsHtml()}</ol>
      </section>
    </div>`;
}

function mount(el: HTMLElement, ctx: ShellContext): () => void {
  render(el);
  const runBtn = qs<HTMLButtonElement>(el, '.check-run');
  const fixBtn = qs<HTMLButtonElement>(el, '.check-fix');
  const sections = qs(el, '.check-sections');
  const findings = qs(el, '.check-findings');
  const gate = qs(el, '.gate');
  const gateBtn = qs<HTMLButtonElement>(gate, '.gate-act');
  let shown: Project | null = null;

  function row(key: (typeof ROWS)[number], value: string): void {
    const dd = qs(el, `[data-row="${key}"]`);
    setText(dd, value || S.common.none);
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
    if (run?.state === 'error') note('down', 'error', run.error);
    else if (running) note('wait', 'wait', C.running);
    else if (!report) note('wait', 'wait', C.idleNote);
    else if (report.ok) note('up', 'check', C.passNote);
    else note('down', 'error', C.failNote);
    paintSections(sections, findings, report);
    fixBtn.disabled = running || !report || report.ok || !shown || !shown.exists;
    paintGate(gate, shown ? gateOf(run) : { tone: 'wait', glyph: 'review', text: C.noProject, passes: false });
    gateBtn.disabled = !shown || !shown.exists;
  }

  function fixPrompt(): string {
    const report = shown ? ctx.checks.last(shown.id).report : null;
    if (!report) return '';
    const lines = report.problems
      .slice(0, FIX_MAX)
      .map((p) => `${p.level} ${p.clause}${p.file ? ` (${p.file}${p.line ? `:${p.line}` : ''})` : ''}: ${p.message}`);
    return C.fixPrompt(report.app ?? shown?.name ?? '', lines, report.problems.length);
  }

  function show(p: Project | null): void {
    const changed = (p?.id ?? '') !== (shown?.id ?? '');
    shown = p;
    const lead = qs(el, '.check-lead');
    setText(lead, p ? C.lead(p.name) : C.noProject);
    setAttr(lead, 'title', lead.textContent || null);
    if (changed || !p) paint(p ? ctx.checks.last(p.id) : null);
    else {
      runBtn.disabled = !p.exists;
      setAttr(runBtn, 'aria-disabled', ctx.checks.last(p.id).state === 'running' ? 'true' : null);
    }
    if (changed && p && p.exists) void ctx.checks.load(p.id);
  }

  gateBtn.addEventListener('click', () => ctx.openPane('build'));

  runBtn.addEventListener('click', () => {
    if (shown) void ctx.checks.run(shown.id);
  });
  fixBtn.addEventListener('click', () => {
    const prompt = fixPrompt();
    if (prompt) void ctx.dock.claude(prompt);
  });

  findings.addEventListener('click', (ev) => {
    const btn = (ev.target as HTMLElement).closest('button.check-row-main');
    const li = btn?.closest<HTMLElement>('.check-row');
    const path = li?.dataset.file;
    if (!path) return;
    const line = Number(li.dataset.line) || 0;
    ctx.openPane('project', { path, line });
  });

  const offProjects = ctx.projects.watch((s) => show(s.list.find((p) => p.id === s.currentId) ?? null));
  const offChecks = ctx.checks.watch((run) => {
    if (shown && run.id === shown.id) paint(run);
  });
  const offOpen = ctx.onOpen('check', (args) => {
    if (args.run === true && shown) void ctx.checks.run(shown.id);
  });
  const offContract = watchContract(() => {
    setHtml(sections, sectionsHtml());
    paintSections(sections, findings, shown ? (ctx.checks.last(shown.id).report ?? null) : null);
  });

  return () => {
    offProjects();
    offChecks();
    offOpen();
    offContract();
  };
}

export const pane: PaneDef = { id: 'check', title: 'Check', icon: 'contract', order: 40, group: 'steps', mount };
