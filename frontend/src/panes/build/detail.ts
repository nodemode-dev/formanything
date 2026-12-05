import { ago, esc, icon, qs, S, setAttr, setHtml, setText } from '../../shell';
import { meta, shownState } from './steps';
import type { StepRow } from './steps';
import { F } from './found';

const B = S.build;

export const D = {
  stepsTab: 'Steps',
  stepTab: 'Step',
  desktopTab: 'Desktop',
  runTab: 'Run App',
  what: 'What It Does',
  command: 'Command',
  clause: 'Clause',
  last: 'Last Run',
  exit: 'Exit code',
  lines: 'Log',
  never: 'Not run yet',
  readLog: 'Show Log',
  pick: 'Choose a step at the left.',
  icon: 'Icon',
  iconLead: "The desktop steps need the app's own icon. Set it in the project's Overview.",
  iconReading: 'Reading the icon...',
  iconOwn: 'Your own image is set: the desktop steps can use it.',
  iconStandIn: 'A plain square stands in for the icon until you choose your own image.',
  iconNone: 'No icon yet: the desktop steps cannot start without one.',
  iconOpen: 'Open Overview',
  readiness: 'Readiness',
  logTitle: 'Build Log',
};

const GLYPH: Record<string, string> = { none: 'idle', waiting: 'wait', running: 'wait', passed: 'check', failed: 'error', cancelled: 'stopped', blocked: 'warn', unready: 'warn', absent: 'idle', found: 'check' };
const TONE: Record<string, string | null> = { none: null, waiting: 'wait', running: 'accent', passed: 'up', failed: 'down', cancelled: 'wait', blocked: 'down', unready: 'wait', absent: null, found: 'up' };

export function detailHtml(): string {
  return `
    <div class="bd" data-state="none">
      <div class="bd-head">
        <span class="bd-glyph">${icon('idle')}</span>
        <h2 class="bd-title">${esc(D.pick)}</h2>
        <span class="chip bd-state">${esc(B.state.none)}</span>
      </div>
      <p class="bd-meta">&nbsp;</p>
      <dl class="ws-kv bd-kv">
        <dt>${esc(D.what)}</dt><dd class="bd-what">&nbsp;</dd>
        <dt>${esc(D.command)}</dt><dd class="bd-command mono">&nbsp;</dd>
        <dt>${esc(D.clause)}</dt><dd class="bd-clause mono">&nbsp;</dd>
        <dt>${esc(D.last)}</dt><dd class="bd-last">&nbsp;</dd>
        <dt>${esc(D.exit)}</dt><dd class="bd-exit mono">&nbsp;</dd>
      </dl>
    </div>`;
}

export function paintDetail(box: HTMLElement, r: StepRow | null, now: number): void {
  const shown = r ? shownState(r) : 'none';
  if (box.dataset.state !== shown) {
    box.dataset.state = shown;
    setHtml(qs(box, '.bd-glyph'), icon(GLYPH[shown] ?? 'idle'));
  }
  setText(qs(box, '.bd-title'), r ? r.title : D.pick);
  const chip = qs(box, '.bd-state');
  setText(chip, shown === 'found' ? F.state : (B.state[shown] ?? shown));
  setAttr(chip, 'data-tone', TONE[shown] ?? null);
  const line = r ? meta(r, shown, now) : '';
  setText(qs(box, '.bd-meta'), line || BLANK);
  setAttr(qs(box, '.bd-meta'), 'title', line || null);
  setText(qs(box, '.bd-what'), r?.described || BLANK);
  setText(qs(box, '.bd-command'), r?.command || BLANK);
  setText(qs(box, '.bd-clause'), r ? [r.clause, r.level].filter(Boolean).join(' · ') || BLANK : BLANK);
  const ran = r?.started_at ? (r.duration_ms !== null && shown !== 'running' ? B.ran(ago(r.started_at), B.took(r.duration_ms)) : ago(r.started_at)) : r ? D.never : BLANK;
  setText(qs(box, '.bd-last'), ran);
  setText(qs(box, '.bd-exit'), r && r.exit_code !== null && r.exit_code !== undefined ? String(r.exit_code) : BLANK);
}

const BLANK = ' ';
