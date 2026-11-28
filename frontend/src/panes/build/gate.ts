import '../../styles/build.css';
import { esc, icon, qs, S, setAttr, setHtml, setText } from '../../shell';
import type { CheckRun } from '../../shell';

const B = S.build;
const SHOWN_MAX = 6;

export type GateTone = 'up' | 'down' | 'wait';

export interface Gate {
  tone: GateTone;
  glyph: string;
  text: string;
  passes: boolean;
}

export const GONE: Gate = { tone: 'down', glyph: 'warn', text: S.project.missing, passes: false };

export function gateOf(run: CheckRun | null): Gate {
  if (run?.state === 'running') return { tone: 'wait', glyph: 'wait', text: B.gateRunning, passes: false };
  if (run?.state === 'error') return { tone: 'down', glyph: 'error', text: B.gateError(run.error), passes: false };
  const report = run?.report ?? null;
  if (!report) return { tone: 'wait', glyph: 'review', text: B.gateNone, passes: false };
  if (report.ok) return { tone: 'up', glyph: 'check', text: B.gatePass, passes: true };
  const clauses = [...new Set(report.problems.filter((p) => p.level === 'MUST').map((p) => p.clause))];
  const named = clauses.slice(0, SHOWN_MAX).join(', ') + (clauses.length > SHOWN_MAX ? ', ...' : '');
  return { tone: 'down', glyph: 'error', text: B.gateFail(clauses.length, named), passes: false };
}

export function gateHtml(action: string, label: string): string {
  return `<div class="gate" data-tone="wait">
    <span class="gate-glyph">${icon('review')}</span>
    <span class="gate-text">${esc(B.gateNone)}</span>
    <button class="btn gate-act" type="button" data-act="${esc(action)}">${esc(label)}</button>
  </div>`;
}

export function paintGate(box: HTMLElement, gate: Gate): void {
  setAttr(box, 'data-tone', gate.tone);
  setHtml(qs(box, '.gate-glyph'), icon(gate.glyph));
  const text = qs(box, '.gate-text');
  setText(text, gate.text);
  setAttr(text, 'title', gate.text);
}
