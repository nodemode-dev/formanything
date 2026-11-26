import { CONTRACT, esc, setAttr, setText, S } from '../../shell';
import type { Clause, ContractReport } from '../../shell';

const P = S.project;

export type ClauseState = keyof typeof P.states;

function how(c: Clause): string {
  if (c.tool && c.review) return P.levelBoth;
  return c.review ? P.levelReview : P.levelTool;
}

export function clauseStates(report: ContractReport | null): Map<string, ClauseState> {
  const out = new Map<string, ClauseState>();
  if (!report) return out;
  const review = new Set(report.review.map((r) => r.clause));
  for (const p of report.problems) {
    const was = out.get(p.clause);
    if (p.level === 'MUST' || was !== 'fail') out.set(p.clause, p.level === 'MUST' ? 'fail' : 'warn');
  }
  for (const s of CONTRACT) {
    for (const c of s.clauses) {
      if (out.has(c.number)) continue;
      out.set(c.number, review.has(c.number) || !c.tool ? 'review' : 'pass');
    }
  }
  return out;
}

export function clausesHtml(): string {
  return CONTRACT.map(
    (s) => `<section class="clause-sec" data-section="${s.number}" aria-labelledby="clause-sec-${s.number}">
      <h3 id="clause-sec-${s.number}"><span class="clause-sec-num">${s.number}.</span> ${esc(s.title)}</h3>
      <ul class="clause-list">${s.clauses
        .map(
          (c) => `<li class="clause" data-clause="${c.number}" data-state="none">
          <span class="clause-num mono">${c.number}</span>
          <span class="clause-level" data-level="${c.level}">${c.level}</span>
          <span class="clause-text" title="${esc(c.text)}">${esc(c.text)}</span>
          <span class="clause-how">${esc(how(c))}</span>
          <span class="chip clause-state">${esc(P.states.none)}</span>
        </li>`,
        )
        .join('')}</ul>
    </section>`,
  ).join('');
}

const TONE: Record<ClauseState, string> = { none: '', pass: 'up', fail: 'down', warn: 'wait', review: 'accent', running: '' };

export function paintClauses(box: HTMLElement, report: ContractReport | null): void {
  const states = clauseStates(report);
  for (const li of Array.from(box.querySelectorAll<HTMLElement>('.clause'))) {
    const state: ClauseState = states.get(li.dataset.clause ?? '') ?? 'none';
    setAttr(li, 'data-state', state);
    const chip = li.querySelector('.clause-state');
    setText(chip, P.states[state]);
    setAttr(chip, 'data-tone', TONE[state] || null);
  }
}
