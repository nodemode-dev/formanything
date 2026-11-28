import { CONTRACT, esc, icon, patchList, qs, S, sectionOf, setAttr, setText } from '../../shell';
import type { ContractReport, Explained, KeyedSpec } from '../../shell';

const C = S.check;
const RANK = { MUST: 0, SHOULD: 1, REVIEW: 2 } as const;
let made = 0;
let round = 0;
let lastKeys = '';

export interface Row {
  key: string;
  section: number;
  clause: string;
  level: 'MUST' | 'SHOULD' | 'REVIEW';
  rule: string;
  message: string;
  file: string | null;
  line: number | null;
  explain?: Explained | null;
  repeat?: boolean;
}

export function rowsOf(report: ContractReport): Row[] {
  const told = report.explain ?? {};
  const out: Row[] = report.problems.map((p) => ({
    explain: told[p.clause] ?? null,
    key: `p|${p.clause}|${p.file ?? ''}|${p.line ?? ''}|${p.message}`,
    section: sectionOf(p.clause),
    clause: p.clause,
    level: p.level,
    rule: p.rule,
    message: p.message,
    file: p.file,
    line: p.line,
  }));
  for (const r of report.review) {
    out.push({ key: `r|${r.clause}`, section: sectionOf(r.clause), clause: r.clause, level: 'REVIEW', rule: r.rule, message: C.reviewMessage, file: null, line: null });
  }
  for (const m of Array.isArray(report.marked) ? report.marked : []) {
    out.push({ key: `m|${m.clause}|${m.file ?? ''}|${m.message}`, section: sectionOf(m.clause), clause: m.clause, level: 'REVIEW', rule: C.markedRule, message: m.message, file: m.file ?? null, line: m.line ?? null });
  }
  return out;
}

export function sectionsHtml(): string {
  if (!CONTRACT.length) return `<li class="check-sec-wait">${esc(C.sectionsWait)}</li>`;
  return CONTRACT.map(
    (s) => `<li class="check-sec" data-section="${s.number}">
      <span class="check-sec-num">${s.number}.</span><span class="check-sec-title" title="${esc(s.title)}">${esc(s.title)}</span><span class="check-sec-state">${esc(C.sectionNone)}</span>
    </li>`,
  ).join('');
}

function where(r: Row): string {
  if (!r.file) return r.level === 'REVIEW' ? '' : C.folderWide;
  return r.line ? `${r.file}:${r.line}` : r.file;
}

const spec: KeyedSpec<Row> = {
  key: (r) => r.key,
  create: (r) => {
    const li = document.createElement('li');
    li.className = 'check-row';
    const tag = r.file ? 'button' : 'div';
    const open = r.level !== 'REVIEW' && !!r.explain && !r.repeat;
    li.innerHTML = `<${tag} class="check-row-main"${r.file ? ' type="button"' : ''}>
      <span class="check-level"></span>
      <span class="check-clause mono"></span>
      <span class="check-text"><b class="check-rule"></b><span class="check-message"></span></span>
      <span class="check-where mono"></span>
    </${tag}><button class="btn ghost icon check-why" type="button" aria-expanded="${open}" aria-controls="check-why-${++made}" disabled>${icon('chevron')}</button>
    <dl class="check-explain" id="check-why-${made}"${open ? '' : ' hidden'}>
      <dt>${esc(C.whyRows.text)}</dt><dd class="check-explain-text"></dd>
      <dt>${esc(C.whyRows.looked)}</dt><dd class="check-explain-looked"></dd>
      <dt>${esc(C.whyRows.change)}</dt><dd class="check-explain-change"></dd>
    </dl>`;
    const why = qs<HTMLButtonElement>(li, '.check-why');
    why.addEventListener('click', () => {
      const open = why.getAttribute('aria-expanded') !== 'true';
      why.setAttribute('aria-expanded', open ? 'true' : 'false');
      qs(li, '.check-explain').hidden = !open;
    });
    return li;
  },
  update: (li, r) => {
    const level = qs(li, '.check-level');
    setText(level, r.level === 'REVIEW' ? C.reviewLevel : r.level);
    setAttr(level, 'data-level', r.level);
    setText(qs(li, '.check-clause'), r.clause);
    setText(qs(li, '.check-rule'), r.rule);
    setAttr(qs(li, '.check-rule'), 'title', r.rule);
    const msg = qs(li, '.check-message');
    setText(msg, r.message);
    setAttr(msg, 'title', r.message);
    setText(qs(li, '.check-where'), where(r));
    const main = qs(li, '.check-row-main');
    setAttr(main, 'aria-label', r.file ? `${r.clause} ${r.rule}. ${r.message} ${C.openAt(r.file, r.line)}` : null);
    if (r.file) {
      setAttr(li, 'data-file', r.file);
      setAttr(li, 'data-line', r.line ? String(r.line) : null);
    }
    const why = qs<HTMLButtonElement>(li, '.check-why');
    const told = r.level === 'REVIEW' ? null : (r.explain ?? null);
    if (why.disabled !== !told) why.disabled = !told;
    setAttr(why, 'aria-label', told ? C.why(r.clause) : null);
    setAttr(why, 'title', told ? C.why(r.clause) : null);
    setText(qs(li, '.check-explain-text'), told?.text ?? '');
    setText(qs(li, '.check-explain-looked'), told?.looked_at ?? '');
    setText(qs(li, '.check-explain-change'), told?.change ?? '');
    if (!told && why.getAttribute('aria-expanded') === 'true') {
      why.setAttribute('aria-expanded', 'false');
      qs(li, '.check-explain').hidden = true;
    }
  },
};

export function paintSections(box: HTMLElement, list: HTMLElement, report: ContractReport | null): void {
  const rows = report ? rowsOf(report).sort((a, b) => RANK[a.level] - RANK[b.level] || a.section - b.section) : [];
  const told = new Set<string>();
  for (const r of rows) {
    r.repeat = told.has(r.clause);
    told.add(r.clause);
  }
  const keys = rows.map((r) => r.key).join('\n');
  if (keys !== lastKeys) {
    lastKeys = keys;
    round++;
  }
  for (const r of rows) r.key = `${round}|${r.key}`;
  patchList(qs(list, '.check-rows'), rows, spec);
  const count = rows.filter((r) => r.level !== 'REVIEW').length;
  const chip = qs(list, '.check-findings-count');
  setText(chip, !report ? C.findingsNone : C.findingsCount(count, rows.length - count));
  setAttr(chip, 'data-tone', !report ? null : rows.some((r) => r.level === 'MUST') ? 'down' : count ? 'wait' : 'up');
  for (const sec of Array.from(box.querySelectorAll<HTMLElement>('.check-sec'))) {
    const n = Number(sec.dataset.section);
    const mine = rows.filter((r) => r.section === n);
    const findings = mine.filter((r) => r.level !== 'REVIEW');
    const review = mine.length - findings.length;
    const text = !report ? C.sectionNone : mine.length ? C.sectionCount(findings.length, review) : C.sectionClear;
    setText(qs(sec, '.check-sec-state'), text);
    const tone = !report ? null : findings.some((r) => r.level === 'MUST') ? 'down' : findings.length ? 'wait' : 'up';
    setAttr(sec, 'data-tone', tone);
  }
}
