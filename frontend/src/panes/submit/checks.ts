import { esc, qs, S, setAttr, setText } from '../../shell';
import { CHECK_NUMBERS } from './types';
import type { CheckOutcome, CheckResult } from './types';

const T = () => S.submit;
const TONE: Record<string, string | null> = { PASS: 'up', FAIL: 'down', 'NOT RUN': 'wait', idle: null };

export function checksHtml(): string {
  return CHECK_NUMBERS.map(
    (n) => `<li class="sub-check" data-number="${n}" data-status="idle">
      <button class="sub-check-main" type="button" aria-pressed="false">
        <span class="sub-check-num">${n}</span>
        <span class="sub-check-name">${esc(T().checkNames[n - 1])}</span>
        <span class="chip sub-check-status">${esc(T().checkStatus.idle)}</span>
        <span class="sub-check-said">${esc(T().checkIdle)}</span>
      </button>
    </li>`,
  ).join('');
}

export function firstSentence(c: CheckOutcome): string {
  if (c.errors.length) {
    const e = c.errors[0];
    const where = e.file ? ` (${e.file}${e.line ? `:${e.line}` : ''})` : '';
    const more = c.errors.length > 1 ? T().moreErrors(c.errors.length - 1) : '';
    return `${e.message}${where}${more}`;
  }
  if (c.status === 'NOT RUN') return c.reason || T().checkStatus['NOT RUN'];
  return c.notes[0] ?? T().passed;
}

export interface Sentence {
  text: string;
  kind: 'head' | 'error' | 'note';
  file: string;
  line: number;
}

const AT_COMMIT = /^[^\s:]+@[0-9a-f]{7,40}:(.+)$/;

export function projectFile(c: CheckOutcome, file: string): string {
  if (!file || c.number === 1) return '';
  const m = AT_COMMIT.exec(file);
  const rel = m ? m[1] : file;
  if (rel.startsWith('/') || rel.startsWith('submissions/') || rel.startsWith('kit/') || rel.includes('..')) return '';
  return rel;
}

export function sentences(c: CheckOutcome | null): Sentence[] {
  if (!c) return [];
  const out: Sentence[] = c.errors.map((e) => ({
    text: `${T().errorWord} · ${e.rule}${e.file ? ` · ${e.file}${e.line ? `:${e.line}` : ''}` : ''} · ${e.message}`,
    kind: 'error',
    file: projectFile(c, e.file),
    line: e.line || 0,
  }));
  const plain = (text: string): Sentence => ({ text, kind: 'note', file: '', line: 0 });
  if (c.status === 'NOT RUN' && c.reason) out.push(plain(`${T().checkStatus['NOT RUN']} · ${c.reason}`));
  for (const n of c.notes) out.push(plain(`${T().noteWord} · ${n}`));
  if (!out.length && c.status === 'PASS') out.push(plain(T().passed));
  return out;
}

export function paintCheck(li: HTMLElement, c: CheckOutcome | null): void {
  const status = c?.status ?? 'idle';
  if (li.dataset.status !== status) li.dataset.status = status;
  const chip = qs(li, '.sub-check-status');
  setText(chip, T().checkStatus[status as keyof ReturnType<typeof T>['checkStatus']] ?? status);
  setAttr(chip, 'data-tone', TONE[status] ?? null);
  const said = qs(li, '.sub-check-said');
  const text = c ? firstSentence(c) : T().checkIdle;
  setText(said, text);
  setAttr(said, 'title', c ? text : null);
}

export function outcome(result: CheckResult | null, n: number): CheckOutcome | null {
  return result?.checks.find((c) => c.number === n) ?? null;
}
