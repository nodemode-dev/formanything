import './build.css';
import { ago, errorText, esc, icon, listState, qs, S, setAttr, setHtml, setText } from '../../shell';
import type { CheckRun, Columns, PaneDef, Project, ShellContext } from '../../shell';
import { LogView, LOG_SCREEN } from './log';
import { foundLine, foundOutside, machineLine, ORDER, paintStep, plainAddress, shownState, stepsHtml } from './steps';
import { F } from './found';
import type { Overview, Ports, StepRow } from './steps';
import { gateHtml, gateOf, GONE, paintGate } from './gate';
import { Desktop, desktopHtml } from './desktop';
import { D, detailHtml, paintDetail } from './detail';
import { guide, handStage } from '../../guide';
import { watchGuide } from '../../guide/store';
import { G } from '../../guide/strings';

const B = S.build;
const READ_WAIT_MS = 10000;
const START_WAIT_MS = 30000;
const COPY_MAX = 20000;
const TICK_MS = 1000;
const COPIED_MS = 1600;
const RUN_ROWS = ['address', 'window', 'engine', 'identifier', 'version'] as const;

type Facts = Project & { identifier?: string | null; ports?: Ports | null };

interface LogAnswer {
  step: string | null;
  record: Partial<StepRow> | null;
  from: number;
  lines: string[];
  next: number;
  total: number;
}

interface LogEvent {
  id: string;
  step: string;
  from: number;
  lines: string[];
}

function render(el: HTMLElement, ctx: ShellContext, logRoot: HTMLElement): Columns {
  el.classList.add('bp');
  const cols = ctx.workspace.columns(el, {
    key: 'build',
    left: { tabs: [{ id: 'steps', title: D.stepsTab }] },
    centre: { tabs: [{ id: 'step', title: D.stepTab }, { id: 'desktop', title: D.desktopTab }, { id: 'run', title: D.runTab }] },
    right: false,
  });
  cols.left!.acts.innerHTML = `<button class="btn sm build-all" type="button" title="${esc(B.allTitle)}" disabled>${icon('play')}<span>${esc(B.all)}</span></button>`;
  cols.left!.body('steps').innerHTML = `
    <div class="build-steps">
      <p class="build-lead sr-only">${esc(B.noProject)}</p>
      <div class="build-launch-row"><span class="build-launch-label">${esc(B.stepsLead)}</span><span class="chip mono build-launcher" data-empty>&nbsp;</span></div>
      <ol class="steps" aria-label="${esc(B.steps)}">${stepsHtml()}</ol>
      <div class="ws-group"><span>${esc(D.readiness)}</span></div>
      <p class="note build-machine" data-tone="wait"><span class="note-glyph">${icon('engine')}</span><span class="note-text">${esc(B.machineNone)}</span></p>
    </div>`;
  cols.centre.body('step').innerHTML = `
    <div class="build-centre">
      <section class="build-gate" aria-label="${esc(S.check.title)}">${gateHtml('check', B.toCheck)}</section>
      ${detailHtml()}
      <p class="note build-said" data-tone="wait"><span class="note-glyph">${icon('review')}</span><span class="note-text"></span></p>
      <div class="build-hand-row"><button class="btn build-hand" type="button" disabled>${icon('send')}<span class="build-hand-label">${esc(G.hand.build_step_failed(G.programs[guide.agent]))}</span></button><button class="btn ghost build-show-log" type="button">${icon('terminal')}<span>${esc(D.readLog)}</span></button><span class="muted build-hand-note">${esc(G.handStepNote)}</span></div>
    </div>`;
  cols.centre.body('desktop').innerHTML = `
    <div class="build-centre build-desk">
      <section class="build-icon" aria-labelledby="build-icon-title">
        <div class="ws-group"><span id="build-icon-title">${esc(D.icon)}</span></div>
        <div class="build-icon-row"><span class="build-icon-art" data-state="none"><img alt="" width="40" height="40" hidden></span><span class="build-icon-said">${esc(D.iconLead)}</span><button class="btn sm build-icon-open" type="button">${esc(D.iconOpen)}</button></div>
      </section>
      ${desktopHtml()}
    </div>`;
  cols.centre.body('run').innerHTML = `
    <div class="build-centre">
      <section class="build-run" aria-labelledby="build-run-title">
        <div class="build-run-head"><h2 id="build-run-title">${esc(B.runTitle)}</h2>
          <span class="chip build-run-state">${esc(B.notRunning)}</span>
          <button class="btn ghost build-open" type="button" title="${esc(B.openTitle)}" disabled>${icon('external')}<span>${esc(B.open)}</span></button>
          <button class="btn primary build-run-act" type="button" disabled>${icon('play')}<span class="build-run-label">${esc(B.start)}</span></button>
        </div>
        <p class="muted build-run-lead">${esc(B.runLead)}</p>
        <dl class="ws-kv build-kv">${RUN_ROWS.map((k) => `<dt>${esc(B.rows[k])}</dt><dd data-row="${k}" data-empty>${k === 'address' ? `<a class="build-address" target="_blank" rel="noopener noreferrer">${esc(B.notRunning)}</a>` : esc(S.common.none)}</dd>`).join('')}</dl>
      </section>
    </div>`;
  logRoot.classList.add('build-log-bar');
  logRoot.innerHTML = `
      <span class="build-capped"></span>
      <span class="build-log-title">${esc(D.logTitle)}</span>
      <span class="build-log-count mono">${esc(B.lines(0))}</span><span class="build-took"></span>
      <button class="btn sm ghost build-copy" type="button" disabled>${icon('copy')}<span class="build-copy-label">${esc(B.copy)}</span></button>
      <button class="btn sm ghost icon build-jump" type="button" title="${esc(B.jump)}" aria-label="${esc(B.jump)}" disabled>${icon('to-end')}</button>`;
  const logBody = ctx.workspace.bottom.tab('build');
  logBody.classList.add('build-log-root');
  logBody.innerHTML = `
    <div class="list log" data-state="empty" role="log" aria-live="off" tabindex="0" aria-label="${esc(B.log)}">
      <div class="log-lines"></div>
      <div class="list-state"><span class="list-state-text">${esc(B.logNone)}</span></div>
    </div>`;
  return cols;
}

async function copyText(text: string): Promise<boolean> {
  try {
    await navigator.clipboard.writeText(text);
    return true;
  } catch {
    const area = document.createElement('textarea');
    area.value = text;
    area.setAttribute('readonly', '');
    area.className = 'build-copy-area';
    document.body.append(area);
    area.select();
    let done = false;
    try {
      done = document.execCommand('copy');
    } catch {
      done = false;
    }
    area.remove();
    return done;
  }
}

function mount(el: HTMLElement, ctx: ShellContext): () => void {
  const logRoot = ctx.workspace.bottom.acts('build');
  const cols = render(el, ctx, logRoot);
  const list = qs(el, '.steps');
  const logBox = qs(ctx.workspace.bottom.tab('build'), '.log');
  const copyBtn = qs<HTMLButtonElement>(logRoot, '.build-copy');
  const detail = qs(el, '.bd');
  const iconArt = qs(el, '.build-icon-art');
  let iconToken = 0;
  const handBtn = qs<HTMLButtonElement>(el, '.build-hand');
  let handing = false;
  const runBtn = qs<HTMLButtonElement>(el, '.build-run-act');
  const openBtn = qs<HTMLButtonElement>(el, '.build-open');
  const gate = qs(el, '.gate');
  const gateBtn = qs<HTMLButtonElement>(el, '.gate-act');
  const log = new LogView(logBox, qs<HTMLButtonElement>(logRoot, '.build-jump'));
  const desktop = new Desktop(el, ctx);
  const rows = new Map<string, StepRow>();
  let shown: Facts | null = null;
  let ov: Overview | null = null;
  let viewToken = 0;
  let logToken = 0;
  let loading = false;
  let filling = false;
  let queued: LogEvent[] = [];
  let note = { text: '', tone: 'wait', glyph: 'review' };
  let copiedTimer = 0;

  const li = (key: string) => list.querySelector<HTMLElement>(`.step[data-key="${key}"]`);
  const busy = () => [...rows.values()].some((r) => r.state === 'running' || r.state === 'waiting');

  function row(key: (typeof RUN_ROWS)[number], value: string): void {
    const dd = qs(el, `[data-row="${key}"]`);
    if (key === 'address') {
      const a = qs<HTMLAnchorElement>(dd, 'a');
      setText(a, value || B.notRunning);
      setAttr(a, 'title', value || null);
      setAttr(a, 'href', value || null);
    } else {
      setText(dd, value || S.common.none);
    }
    setAttr(dd, 'data-empty', value ? null : '');
  }

  function paintNote(): void {
    const box = qs(el, '.build-said');
    setAttr(box, 'data-tone', note.tone);
    setHtml(qs(box, '.note-glyph'), icon(note.glyph));
    setText(qs(box, '.note-text'), note.text);
  }

  function noteFor(step: string): void {
    const r = rows.get(step);
    if (!r) note = { text: '', tone: 'wait', glyph: 'review' };
    else if (r.state === 'running' && r.serves && r.address) note = { text: B.answers(plainAddress(r.address)), tone: 'up', glyph: 'check' };
    else if (r.state === 'running') note = { text: r.described, tone: 'wait', glyph: 'wait' };
    else if (r.state === 'failed') note = { text: r.summary ?? '', tone: 'down', glyph: 'error' };
    else if (r.state === 'cancelled') note = { text: r.summary ?? '', tone: 'wait', glyph: 'stopped' };
    else if (r.state === 'passed' && r.summary) note = { text: r.summary, tone: 'up', glyph: 'check' };
    else if (r.state === 'passed') note = { text: B.ran(ago(r.started_at), B.took(r.duration_ms ?? 0)), tone: 'up', glyph: 'check' };
    else if (r.offered && foundOutside(r)) note = { text: [foundLine(r), r.blocked ? B.cannot(r.blocked) : r.unready ? B.unready(r.unready) : ''].filter(Boolean).join(' '), tone: 'up', glyph: 'check' };
    else if (r.blocked) note = { text: B.cannot(r.blocked), tone: 'down', glyph: 'warn' };
    else if (r.unready) note = { text: B.unready(r.unready), tone: 'wait', glyph: 'warn' };
    else if (!r.offered) note = { text: r.reason ?? '', tone: 'wait', glyph: 'review' };
    else note = { text: r.described, tone: 'wait', glyph: 'review' };
    paintNote();
  }

  function paintTook(): void {
    const r = rows.get(log.step);
    let text = '';
    if (r?.state === 'running') {
      const at = Date.parse(r.started_at ?? '');
      text = B.running(B.took(Number.isNaN(at) ? 0 : Date.now() - at));
    } else if (r && r.duration_ms !== null && r.state !== 'none') {
      text = B.tookFor(B.took(r.duration_ms));
    }
    setText(qs(logRoot, '.build-took'), text);
  }

  function paintLogHead(): void {
    const r = rows.get(log.step);
    const title = r ? B.logOf(r.title) : D.logTitle;
    const head = qs(logRoot, '.build-log-title');
    setText(head, title);
    setAttr(head, 'title', title);
    setText(qs(logRoot, '.build-log-count'), B.lines(log.end));
    paintTook();
    const capped = log.behind > 0 ? B.behind(log.behind) : log.start > 0 ? B.capped(log.count, log.end) : '';
    setText(qs(logRoot, '.build-capped'), capped);
    setAttr(qs(logRoot, '.build-capped'), 'title', capped || null);
    setAttr(logBox, 'aria-label', r ? B.logLabel(r.title) : B.log);
    const can = log.end > 0 && !loading;
    if (copyBtn.disabled === can) copyBtn.disabled = !can;
    paintHand();
    if (!loading) listState(logBox, log.count ? 'ready' : log.step ? 'empty' : 'empty', log.step ? (r && foundOutside(r) ? F.logFound : B.logEmpty) : B.logNone);
  }
  log.onChange = paintLogHead;

  function paintHand(): void {
    const r = rows.get(log.step);
    const label = G.hand.build_step_failed(G.programs[guide.agent]);
    setText(qs(handBtn, '.build-hand-label'), label);
    setAttr(handBtn, 'title', r ? `${label}: ${r.title}` : label);
    const can = !!shown && r?.state === 'failed' && !handing;
    if (handBtn.disabled === can) handBtn.disabled = !can;
  }

  function paintRun(): void {
    const r = rows.get('run');
    const ports = ov?.ports ?? shown?.ports ?? null;
    const running = r?.state === 'running';
    const up = running && !!r?.address;
    const chip = qs(el, '.build-run-state');
    setText(chip, up ? B.state.running : running ? B.starting : B.notRunning);
    setAttr(chip, 'data-tone', up ? 'up' : running ? 'wait' : null);
    row('address', up ? (r?.address ?? '') : '');
    row('window', ports?.window ? String(ports.window) : '');
    row('engine', ports?.engine ? String(ports.engine) : '');
    row('identifier', shown?.identifier ?? '');
    row('version', shown?.version ?? '');
    if (openBtn.disabled === up) openBtn.disabled = !up;
    setText(qs(el, '.build-run-label'), running ? B.stop : B.start);
    const glyph = running ? 'stop' : 'play';
    const svg = runBtn.querySelector('svg');
    if (svg && svg.dataset.glyph !== glyph) {
      const holder = document.createElement('span');
      holder.innerHTML = icon(glyph);
      const fresh = holder.firstElementChild as SVGElement;
      fresh.dataset.glyph = glyph;
      svg.replaceWith(fresh);
    }
    const can = !!r && (running || (!busy() && r.offered && !r.blocked && !r.unready));
    if (runBtn.disabled === can) runBtn.disabled = !can;
    setAttr(runBtn, 'aria-label', running ? B.stopLabel : B.startLabel(r?.title ?? B.runTitle));
  }

  function paintRows(): void {
    const now = Date.now();
    const held = busy();
    const allBtn = qs<HTMLButtonElement>(el, '.build-all');
    const can = !held && [...rows.values()].some((r) => !r.serves && r.offered && !r.blocked && !r.unready);
    if (allBtn.disabled === can) allBtn.disabled = !can;
    for (const key of ORDER) {
      const item = li(key);
      const r = rows.get(key);
      if (item && r) paintStep(item, r, held, now);
    }
    paintDetail(detail, rows.get(log.step) ?? null, now);
    const made = rows.get('desktop-build');
    const own = made?.bundles?.length ? made.bundles : null;
    desktop.bundles(own ?? (made?.state === 'running' ? null : ov?.bundles), made?.state === 'running', !own && !!ov?.bundles?.length);
    paintTook();
    paintRun();
    paintHand();
  }

  function paintSelection(): void {
    for (const key of ORDER) {
      const item = li(key);
      if (item) setAttr(item, 'aria-selected', key === log.step ? 'true' : 'false');
    }
    paintDetail(detail, rows.get(log.step) ?? null, Date.now());
  }

  async function readIcon(): Promise<void> {
    const mine = ++iconToken;
    const said = qs(el, '.build-icon-said');
    const img = qs<HTMLImageElement>(iconArt, 'img');
    if (!shown || !shown.exists) {
      setAttr(iconArt, 'data-state', 'none');
      img.hidden = true;
      setText(said, D.iconLead);
      return;
    }
    setText(said, D.iconReading);
    try {
      const got = await ctx.engine.get<{ set: boolean; stand_in: boolean; small: string }>(`/api/projects/${encodeURIComponent(shown.id)}/icon`, READ_WAIT_MS);
      if (mine !== iconToken) return;
      setAttr(iconArt, 'data-state', got.set ? (got.stand_in ? 'stand-in' : 'own') : 'none');
      if (got.small && img.getAttribute('src') !== got.small) img.src = got.small;
      img.hidden = !got.small;
      setText(said, got.set ? (got.stand_in ? D.iconStandIn : D.iconOwn) : D.iconNone);
    } catch (err) {
      if (mine === iconToken) setText(said, errorText(err));
    }
  }

  async function loadLog(step: string): Promise<void> {
    if (!shown) return;
    const id = shown.id;
    const token = ++logToken;
    loading = true;
    queued = [];
    log.reset(step);
    paintSelection();
    noteFor(step);
    listState(logBox, 'loading', B.logLoading);
    const url = (since: number) => `/api/projects/${encodeURIComponent(id)}/build?step=${encodeURIComponent(step)}&since=${since}&lines=${LOG_SCREEN}`;
    try {
      let got = await ctx.engine.get<LogAnswer>(url(0), READ_WAIT_MS);
      if (token !== logToken) return;
      if (got.total > got.next) {
        got = await ctx.engine.get<LogAnswer>(url(Math.max(0, got.total - LOG_SCREEN)), READ_WAIT_MS);
        if (token !== logToken) return;
      }
      loading = false;
      log.reset(step, got.from);
      log.append(got.from, got.lines);
      for (const ev of queued) if (!log.append(ev.from, ev.lines)) break;
      queued = [];
      log.toEnd();
      paintLogHead();
    } catch (err) {
      if (token !== logToken) return;
      loading = false;
      listState(logBox, 'error', errorText(err));
    }
  }

  async function fill(step: string): Promise<void> {
    if (!shown || filling || loading || log.step !== step) return;
    const id = shown.id;
    const token = logToken;
    filling = true;
    try {
      for (;;) {
        const got = await ctx.engine.get<LogAnswer>(`/api/projects/${encodeURIComponent(id)}/build?step=${encodeURIComponent(step)}&since=${log.end}&lines=${LOG_SCREEN}`, READ_WAIT_MS);
        if (token !== logToken) return;
        if (!log.append(got.from, got.lines)) {
          filling = false;
          void loadLog(step);
          return;
        }
        if (!got.lines.length || got.next >= got.total) break;
      }
    } catch {
      return;
    } finally {
      filling = false;
    }
  }

  function choose(): string {
    if (ov?.running) return ov.running;
    let best = '';
    let at = '';
    for (const r of rows.values()) {
      if (r.started_at && r.started_at > at) {
        at = r.started_at;
        best = r.step;
      }
    }
    return best || ORDER[0];
  }

  async function refresh(reload = false): Promise<void> {
    if (!shown || !shown.exists) return;
    const id = shown.id;
    const token = viewToken;
    try {
      const got = await ctx.engine.get<Overview>(`/api/projects/${encodeURIComponent(id)}/build/steps`, READ_WAIT_MS);
      if (token !== viewToken) return;
      ov = got;
      rows.clear();
      for (const r of got.steps) rows.set(r.step, r);
      const launcher = qs(el, '.build-launcher');
      setText(launcher, got.launcher ? `./${got.launcher}` : ' ');
      setAttr(launcher, 'data-empty', got.launcher ? null : '');
      setText(qs(el, '.build-machine .note-text'), machineLine(got.machine));
      setAttr(qs(el, '.build-machine'), 'data-tone', got.machine ? (Object.values(got.machine.needs).every((n) => n.ok) ? 'up' : 'down') : 'wait');
      desktop.limits(got.limits);
      desktop.rust(got.rust);
      paintRows();
      if (!log.step || reload) void loadLog(log.step || choose());
      else noteFor(log.step);
    } catch (err) {
      if (token !== viewToken) return;
      note = { text: errorText(err), tone: 'down', glyph: 'error' };
      paintNote();
    }
  }

  function clear(): void {
    rows.clear();
    ov = null;
    logToken++;
    loading = false;
    log.reset('');
    paintSelection();
    for (const key of ORDER) {
      const item = li(key);
      if (!item) continue;
      setAttr(item, 'data-state', 'none');
      setText(qs(item, '.step-command'), '');
      setText(qs(item, '.step-meta'), B.state.none);
      const chip = qs(item, '.step-state');
      setText(chip, B.state.none);
      setAttr(chip, 'data-tone', null);
      qs<HTMLButtonElement>(item, '.step-act').disabled = true;
    }
    const launcher = qs(el, '.build-launcher');
    setText(launcher, ' ');
    setAttr(launcher, 'data-empty', '');
    qs<HTMLButtonElement>(el, '.build-all').disabled = true;
    desktop.bundles(null, false);
    setText(qs(el, '.build-machine .note-text'), B.machineNone);
    note = { text: '', tone: 'wait', glyph: 'review' };
    paintNote();
    paintRun();
    paintLogHead();
  }

  function paintGateFor(run: CheckRun | null): void {
    const g = shown && !shown.exists ? GONE : gateOf(run);
    paintGate(gate, g);
    const report = !!run?.report;
    setText(gateBtn, report || run?.state === 'running' ? B.toCheck : B.runCheck);
    setAttr(gateBtn, 'data-act', report || run?.state === 'running' ? 'check' : 'run-check');
    gateBtn.disabled = !shown || !shown.exists || run?.state === 'running';
  }

  function show(p: Facts | null): void {
    const changed = (p?.id ?? '') !== (shown?.id ?? '');
    shown = p;
    setText(qs(el, '.build-lead'), p ? B.lead(p.name) : B.noProject);
    if (!changed) {
      paintRun();
      if (p) paintGateFor(ctx.checks.last(p.id));
      return;
    }
    viewToken++;
    clear();
    paintGateFor(p ? ctx.checks.last(p.id) : null);
    void readIcon();
    if (p && p.exists) {
      void refresh();
      void ctx.checks.load(p.id);
    }
  }

  async function start(step: string): Promise<void> {
    if (!shown) return;
    const id = shown.id;
    ctx.workspace.bottom.show('build');
    try {
      await ctx.engine.post(`/api/projects/${encodeURIComponent(id)}/build`, { steps: step }, START_WAIT_MS);
    } catch (err) {
      if (log.step !== step && rows.has(step)) await loadLog(step);
      note = { text: errorText(err), tone: 'down', glyph: 'error' };
      paintNote();
      return;
    }
    void refresh();
  }

  async function cancel(): Promise<void> {
    if (!shown) return;
    try {
      await ctx.engine.post(`/api/projects/${encodeURIComponent(shown.id)}/build/cancel`);
    } catch (err) {
      note = { text: errorText(err), tone: 'down', glyph: 'error' };
      paintNote();
    }
  }

  async function copyLog(): Promise<void> {
    if (!shown || !log.step) return;
    const id = shown.id;
    const step = log.step;
    const label = qs(logRoot, '.build-copy-label');
    let text = log.text();
    try {
      const parts: string[] = [];
      let since = 0;
      for (;;) {
        const got = await ctx.engine.get<LogAnswer>(`/api/projects/${encodeURIComponent(id)}/build?step=${encodeURIComponent(step)}&since=${since}`, READ_WAIT_MS);
        parts.push(...got.lines);
        if (!got.lines.length || got.next >= got.total || parts.length >= COPY_MAX) break;
        since = got.next;
      }
      text = parts.join('\n');
    } catch {
      text = log.text();
    }
    const ok = await copyText(text);
    setText(label, ok ? B.copied : B.copyFailed);
    window.clearTimeout(copiedTimer);
    copiedTimer = window.setTimeout(() => setText(label, B.copy), COPIED_MS);
  }

  list.addEventListener('click', (ev) => {
    const target = ev.target as HTMLElement;
    const item = target.closest<HTMLElement>('.step');
    const key = item?.dataset.key;
    if (!key) return;
    const act = target.closest<HTMLButtonElement>('.step-act');
    if (act) {
      if (act.dataset.act === 'cancel') void cancel();
      else void start(key);
      return;
    }
    if (!target.closest('.step-main')) return;
    if (cols.centre.selected() !== 'step') cols.centre.select('step');
    if (log.step !== key) void loadLog(key);
  });
  qs(el, '.build-show-log').addEventListener('click', () => ctx.workspace.bottom.show('build'));
  qs(el, '.build-icon-open').addEventListener('click', () => ctx.openPane('project'));
  list.addEventListener('keydown', (ev) => {
    if (ev.key !== 'ArrowDown' && ev.key !== 'ArrowUp') return;
    const mains = Array.from(list.querySelectorAll<HTMLButtonElement>('.step-main'));
    const at = mains.indexOf(document.activeElement as HTMLButtonElement);
    if (at < 0) return;
    ev.preventDefault();
    const next = mains[Math.min(mains.length - 1, Math.max(0, at + (ev.key === 'ArrowDown' ? 1 : -1)))];
    next?.focus();
    next?.click();
  });
  runBtn.addEventListener('click', () => {
    if (rows.get('run')?.state === 'running') void cancel();
    else void start('run');
  });
  openBtn.addEventListener('click', () => {
    const address = rows.get('run')?.address;
    if (address) window.open(address, '_blank', 'noopener');
  });
  copyBtn.addEventListener('click', () => void copyLog());
  handBtn.addEventListener('click', () => {
    const step = log.step;
    if (!shown || !step) return;
    handing = true;
    paintHand();
    void handStage(ctx, shown.id, { stage: 'build_step_failed', step })
      .catch((err) => {
        note = { text: errorText(err), tone: 'down', glyph: 'error' };
        paintNote();
      })
      .finally(() => {
        handing = false;
        paintHand();
      });
  });
  qs(el, '.build-all').addEventListener('click', () => void start('all'));
  gateBtn.addEventListener('click', () => {
    if (gateBtn.dataset.act === 'run-check' && shown) void ctx.checks.run(shown.id);
    else ctx.openPane('check');
  });

  const offLive = ctx.live.on('build', (ev) => {
    const d = ev.data as Partial<LogEvent & StepRow> & { id?: string };
    if (!shown || d?.id !== shown.id) return;
    if (ev.name === 'build.log' && typeof d.step === 'string' && Array.isArray(d.lines) && typeof d.from === 'number') {
      if (d.step !== log.step) return;
      if (loading) queued.push(d as LogEvent);
      else if (!log.append(d.from, d.lines)) void fill(d.step);
      return;
    }
    if (ev.name === 'build.step' && typeof d.step === 'string') {
      const r = rows.get(d.step);
      if (r) {
        for (const k of ['state', 'started_at', 'ended_at', 'duration_ms', 'exit_code', 'summary', 'lines', 'address', 'bundles'] as const) {
          if (k in d) (r as unknown as Record<string, unknown>)[k] = d[k];
        }
        paintRows();
      }
      if (d.state === 'running' && !d.address) void loadLog(d.step);
      else if (d.step === log.step) noteFor(d.step);
      if (d.state !== 'running' && d.step === log.step) void fill(d.step);
      if (d.state !== 'running') void refresh();
      if (d.state !== 'running' && d.step === 'install') void readIcon();
      return;
    }
    void refresh();
  });
  async function reopened(): Promise<void> {
    const step = log.step;
    const before = step ? rows.get(step)?.started_at : null;
    await refresh();
    if (!step || step !== log.step) return;
    if (before && rows.get(step)?.started_at === before) void fill(step);
    else void loadLog(step);
  }
  const offOpened = ctx.live.on(ctx.live.opened, () => void reopened());
  const offProjects = ctx.projects.watch((s) => show((s.list.find((p) => p.id === s.currentId) as Facts | undefined) ?? null));
  const offChecks = ctx.checks.watch((run) => {
    if (shown && run.id === shown.id) paintGateFor(run);
  });
  const tick = window.setInterval(() => {
    if ([...rows.values()].some((r) => shownState(r) === 'running')) paintRows();
  }, TICK_MS);

  const offAgent = watchGuide(ctx, paintHand);
  return () => {
    offAgent();
    offLive();
    offOpened();
    offProjects();
    offChecks();
    window.clearInterval(tick);
    window.clearTimeout(copiedTimer);
  };
}

export const pane: PaneDef = { id: 'build', title: 'Build', icon: 'build', order: 50, group: 'steps', place: 'step', mount };
