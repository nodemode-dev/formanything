import { ago, esc, patchList, qs, setAttr, setText } from '../shell';
import type { CheckRun, Finding, ShellContext } from '../shell';
import type { BottomApi } from './api';
import { W } from './strings';

interface Row {
  key: string;
  level: 'MUST' | 'SHOULD' | 'REVIEW';
  clause: string;
  message: string;
  file: string | null;
  line: number | null;
}

type Filter = 'all' | 'MUST' | 'SHOULD' | 'REVIEW';
const FILTERS: Filter[] = ['all', 'MUST', 'SHOULD', 'REVIEW'];
const LABEL: Record<Filter, string> = { all: W.problems.all, MUST: W.problems.must, SHOULD: W.problems.should, REVIEW: W.problems.review };

function rowsOf(run: CheckRun | null): Row[] {
  const r = run?.report;
  if (!r) return [];
  const seen = new Map<string, number>();
  const key = (base: string): string => {
    const n = (seen.get(base) ?? 0) + 1;
    seen.set(base, n);
    return `${base}#${n}`;
  };
  const found: Row[] = r.problems.map((f: Finding) => ({ key: key(`${f.level}|${f.clause}|${f.file ?? ''}|${f.line ?? ''}|${f.rule}`), level: f.level, clause: f.clause, message: f.message, file: f.file, line: f.line }));
  const review: Row[] = r.review.map((v) => ({ key: key(`REVIEW|${v.clause}|${v.rule}`), level: 'REVIEW' as const, clause: v.clause, message: v.rule, file: null, line: null }));
  return [...found.filter((x) => x.level === 'MUST'), ...found.filter((x) => x.level === 'SHOULD'), ...review];
}

export function mountProblems(ctx: ShellContext, bottom: BottomApi): void {
  const box = bottom.tab('problems');
  box.innerHTML = `
    <div class="ws-pr-bar">
      <div class="segbar sm ws-pr-filters" role="group">${FILTERS.map((f) => `<button type="button" class="ws-pr-filter" data-filter="${f}" aria-pressed="${f === 'all'}">${esc(LABEL[f])}<em>0</em></button>`).join('')}</div>
      <span class="ws-pr-when"></span>
    </div>
    <ul class="ws-rows ws-pr-rows" role="list"></ul>
    <p class="ws-empty ws-pr-said"></p>`;
  const rowsEl = qs(box, '.ws-pr-rows');
  const said = qs(box, '.ws-pr-said');
  let filter: Filter = 'all';
  let run: CheckRun | null = null;

  function paint(): void {
    const p = ctx.projects.current();
    const all = rowsOf(run);
    const shown = filter === 'all' ? all : all.filter((r) => r.level === filter);
    for (const f of FILTERS) {
      const b = qs(box, `[data-filter="${f}"]`);
      setText(qs(b, 'em'), String(f === 'all' ? all.length : all.filter((r) => r.level === f).length));
      setAttr(b, 'aria-pressed', f === filter ? 'true' : 'false');
    }
    patchList<Row>(rowsEl, shown, {
      key: (r) => r.key,
      create: () => {
        const li = document.createElement('li');
        li.innerHTML = `<button type="button" class="ws-row ws-pr-row"><span class="ws-pr-level"></span><span class="ws-pr-clause"></span><span class="ws-pr-msg"></span><span class="ws-row-meta"></span></button>`;
        return li;
      },
      update: (li, r) => {
        const b = qs(li, 'button');
        setAttr(b, 'data-level', r.level);
        setAttr(b, 'title', `${W.problems.open}: ${r.clause} · ${r.message}`);
        b.dataset.clause = r.clause;
        b.dataset.file = r.file ?? '';
        b.dataset.line = r.line === null ? '' : String(r.line);
        setText(qs(li, '.ws-pr-level'), LABEL[r.level]);
        setText(qs(li, '.ws-pr-clause'), r.clause);
        setText(qs(li, '.ws-pr-msg'), r.message);
        setText(qs(li, '.ws-row-meta'), r.file ? (r.line ? `${r.file}:${r.line}` : r.file) : '');
      },
    });
    let text = '';
    if (!p) text = W.problems.noProject;
    else if (run?.state === 'running') text = W.problems.running;
    else if (run?.state === 'error') text = W.problems.failed(run.error);
    else if (!run?.report) text = W.problems.none;
    else if (!all.length) text = W.problems.clean;
    setText(said, text);
    if (said.hidden !== !text) said.hidden = !text;
    setText(qs(box, '.ws-pr-when'), run?.report && run.at ? W.problems.ran(ago(run.at)) : '');
    const failing = run?.report ? run.report.counts.must_failed + run.report.counts.should_failed : null;
    bottom.count('problems', failing);
  }

  box.addEventListener('click', (e) => {
    const f = (e.target as Element).closest<HTMLElement>('.ws-pr-filter');
    if (f) {
      filter = (f.dataset.filter as Filter) ?? 'all';
      paint();
      return;
    }
    const b = (e.target as Element).closest<HTMLElement>('.ws-pr-row');
    if (!b) return;
    const args: Record<string, unknown> = { clause: b.dataset.clause ?? '' };
    if (b.dataset.file) args.file = b.dataset.file;
    if (b.dataset.line) args.line = Number(b.dataset.line);
    ctx.openPane('check', args);
  });

  let forId = '';
  let loaded = '';
  ctx.projects.watch((s) => {
    const id = s.currentId;
    if (id !== forId) {
      forId = id;
      run = id ? ctx.checks.last(id) : null;
    }
    if (id && id !== loaded && s.list.some((x) => x.id === id && x.exists)) {
      loaded = id;
      void ctx.checks.load(id);
    }
    paint();
  });
  ctx.checks.watch((r) => {
    if (r.id !== ctx.projects.state().currentId) return;
    run = r;
    paint();
  });
  window.setInterval(() => {
    if (run?.report) setText(qs(box, '.ws-pr-when'), W.problems.ran(ago(run.at)));
  }, 60000);
  paint();
}
