import { CONTRACT, esc, icon, listState, patchList, qs, S, sectionOf, setAttr, setText } from '../../shell';
import type { ContractReport, Explained, KeyedSpec } from '../../shell';
import { K } from './strings';

const C = S.check;
const LEVELS = ['MUST', 'SHOULD', 'REVIEW'] as const;
const RANK = { MUST: 0, SHOULD: 1, REVIEW: 2 } as const;
const GLYPH = { MUST: 'error', SHOULD: 'warn', REVIEW: 'review' } as const;
let round = 0;
let lastKeys = '';

export type Level = (typeof LEVELS)[number];

export interface Row {
  key: string;
  section: number;
  clause: string;
  level: Level;
  rule: string;
  message: string;
  file: string | null;
  line: number | null;
  explain?: Explained | null;
  repeat?: boolean;
}

type Item = { head: Level; count: number; key: string } | { row: Row; key: string; selected: boolean };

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
  out.sort((a, b) => RANK[a.level] - RANK[b.level] || a.section - b.section);
  const seen = new Set<string>();
  for (const r of out) {
    r.repeat = seen.has(r.clause);
    seen.add(r.clause);
  }
  return out;
}

export function where(r: Row): string {
  if (!r.file) return r.level === 'REVIEW' ? '' : C.folderWide;
  return r.line ? `${r.file}:${r.line}` : r.file;
}

export function sectionsHtml(): string {
  if (!CONTRACT.length) return `<li class="check-sec-wait">${esc(C.sectionsWait)}</li>`;
  return CONTRACT.map(
    (s) => `<li class="check-sec" data-section="${s.number}">
      <span class="check-sec-glyph">${icon('idle')}</span><span class="check-sec-title" title="${esc(`${s.number}. ${s.title}`)}">${esc(s.title)}</span><span class="check-sec-state">${esc(C.sectionNone)}</span>
    </li>`,
  ).join('');
}

const spec: KeyedSpec<Item> = {
  key: (item) => item.key,
  create: (item) => {
    const li = document.createElement('li');
    if ('head' in item) {
      li.className = 'ck-head';
      li.dataset.level = item.head;
      li.innerHTML = `<span class="ck-head-glyph">${icon(GLYPH[item.head])}</span><span class="ck-head-title">${esc(K.groups[item.head])}</span><span class="ck-head-count mono"></span>`;
      return li;
    }
    li.className = 'ck-row';
    li.dataset.level = item.row.level;
    li.innerHTML = `<button class="ck-row-main" type="button" aria-pressed="false">
      <span class="ck-row-glyph">${icon(GLYPH[item.row.level])}</span>
      <span class="ck-row-text"><span class="ck-row-top"><span class="ck-row-clause mono"></span><span class="ck-row-rule"></span></span><span class="ck-row-where mono"></span></span>
    </button>`;
    return li;
  },
  update: (li, item) => {
    if ('head' in item) {
      setText(qs(li, '.ck-head-count'), String(item.count));
      return;
    }
    const r = item.row;
    setText(qs(li, '.ck-row-clause'), r.clause);
    setText(qs(li, '.ck-row-rule'), r.rule);
    const at = where(r) || r.message;
    setText(qs(li, '.ck-row-where'), at);
    setAttr(qs(li, '.ck-row-where'), 'data-plain', r.file ? null : '');
    const main = qs(li, '.ck-row-main');
    setAttr(main, 'title', `${r.clause} ${r.rule}. ${r.message}`);
    setAttr(main, 'aria-pressed', item.selected ? 'true' : 'false');
    setAttr(li, 'aria-selected', item.selected ? 'true' : 'false');
    setAttr(li, 'data-row', r.key);
  },
};

export function paintFindings(list: HTMLElement, report: ContractReport | null, rows: Row[], selected: string, noProject: boolean): void {
  const keys = rows.map((r) => r.key).join('\n');
  if (keys !== lastKeys) {
    lastKeys = keys;
    round++;
  }
  const items: Item[] = [];
  for (const level of LEVELS) {
    const mine = rows.filter((r) => r.level === level);
    if (!mine.length) continue;
    items.push({ head: level, count: mine.length, key: `${round}|h|${level}` });
    for (const row of mine) items.push({ row, key: `${round}|${row.key}`, selected: row.key === selected });
  }
  patchList(qs(list, '.ck-rows'), items, spec);
  listState(list, rows.length ? 'ready' : 'empty', noProject ? K.listNoProject : !report ? K.listNone : K.listClear);
}

export function paintSections(box: HTMLElement, rows: Row[], report: ContractReport | null): void {
  for (const sec of Array.from(box.querySelectorAll<HTMLElement>('.check-sec'))) {
    const n = Number(sec.dataset.section);
    const mine = rows.filter((r) => r.section === n);
    const findings = mine.filter((r) => r.level !== 'REVIEW');
    const review = mine.length - findings.length;
    const text = !report ? C.sectionNone : mine.length ? C.sectionCount(findings.length, review) : C.sectionClear;
    const state = qs(sec, '.check-sec-state');
    setText(state, text);
    setAttr(state, 'title', text);
    const tone = !report ? null : findings.some((r) => r.level === 'MUST') ? 'down' : findings.length ? 'wait' : review ? 'review' : 'up';
    if ((sec.dataset.tone ?? null) !== tone) {
      setAttr(sec, 'data-tone', tone);
      qs(sec, '.check-sec-glyph').innerHTML = icon(tone === 'up' ? 'check' : tone === 'down' ? 'error' : tone === 'wait' ? 'warn' : tone === 'review' ? 'review' : 'idle');
    }
  }
}
