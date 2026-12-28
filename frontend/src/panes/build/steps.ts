import { ago, esc, icon, qs, S, setAttr, setHtml, setText } from '../../shell';
import type { Bundle, Rust } from './desktop';
import { F } from './found';
import type { Evidence } from './found';

const B = S.build;

export interface Need {
  ok: boolean;
  found: string | null;
  reason: string;
  path?: string;
  where?: string;
}

export interface StepRow {
  step: string;
  title: string;
  args: string[];
  command: string | null;
  described: string;
  clause: string;
  level: string;
  offered: boolean;
  reason: string | null;
  needs: string[];
  serves: boolean;
  state: string;
  started_at: string | null;
  ended_at: string | null;
  duration_ms: number | null;
  exit_code: number | null;
  summary: string | null;
  lines: number;
  address: string | null;
  blocked: string | null;
  unready: string | null;
  bundles: Bundle[] | null;
  evidence?: Evidence;
}

export interface Ports {
  window: number | null;
  preview: number | null;
  engine: number | null;
}

export interface Overview {
  id: string;
  launcher: string | null;
  steps: StepRow[];
  running: string | null;
  machine: { probed_at: string; needs: Record<string, Need> } | null;
  ports: Ports;
  rust?: Rust;
  limits?: string[];
  bundles?: Bundle[];
}

export const ORDER = ['doctor', 'install', 'install-desktop', 'build', 'freeze', 'cargo-check', 'desktop-build', 'run'] as const;

export type Shown = 'none' | 'waiting' | 'running' | 'passed' | 'failed' | 'cancelled' | 'blocked' | 'unready' | 'absent' | 'found';

export function foundOutside(r: StepRow): boolean {
  return r.state === 'none' && !!r.evidence?.found;
}

export function foundLine(r: StepRow): string {
  return F.meta(r.evidence?.what ?? '', ago(r.evidence?.when || null));
}

export function shownState(r: StepRow): Shown {
  if (r.state === 'running' || r.state === 'waiting') return r.state;
  if (!r.offered) return 'absent';
  if (foundOutside(r)) return 'found';
  if (r.blocked) return 'blocked';
  if (r.unready) return 'unready';
  if (r.state === 'passed' || r.state === 'failed' || r.state === 'cancelled') return r.state;
  return 'none';
}

const GLYPH: Record<Shown, string> = {
  none: 'idle',
  waiting: 'wait',
  running: 'wait',
  passed: 'check',
  failed: 'error',
  cancelled: 'stopped',
  blocked: 'warn',
  unready: 'warn',
  absent: 'idle',
  found: 'check',
};

const TONE: Record<Shown, string | null> = {
  none: null,
  waiting: 'wait',
  running: 'accent',
  passed: 'up',
  failed: 'down',
  cancelled: 'wait',
  blocked: 'down',
  unready: 'wait',
  absent: null,
  found: 'up',
};

export function stepsHtml(): string {
  return ORDER.map(
    (key) => `<li class="step" data-key="${key}" data-state="none" aria-selected="false">
      <span class="step-glyph">${icon('idle')}</span>
      <button class="step-main" type="button">
        <span class="step-line"><span class="step-title">${esc(B.titles[key] ?? key)}</span><span class="step-command mono"></span></span>
        <span class="step-meta">${esc(B.state.none)}</span>
      </button>
      <span class="chip step-state">${esc(B.state.none)}</span>
      <button class="btn step-act" type="button" disabled>${icon('play').replace('<svg ', '<svg data-glyph="play" ')}<span class="step-act-label">${esc(B.start)}</span></button>
    </li>`,
  ).join('');
}

export function plainAddress(address: string): string {
  return address.split('#')[0];
}

export function meta(r: StepRow, shown: Shown, now: number): string {
  if (shown === 'absent') return r.reason ?? '';
  if (shown === 'running') {
    const at = Date.parse(r.started_at ?? '');
    const run = r.serves && r.address ? `${plainAddress(r.address)} · ` : '';
    return run + B.running(B.took(Number.isNaN(at) ? 0 : now - at));
  }
  if (shown === 'waiting') return B.waiting;
  if (shown === 'found') return foundLine(r);
  if (shown === 'blocked') return B.cannot(r.blocked ?? '');
  if (shown === 'unready') return B.unready(r.unready ?? '');
  if (r.state === 'failed' || r.state === 'cancelled') return r.summary ?? '';
  if (r.started_at && r.duration_ms !== null) return B.ran(ago(r.started_at), B.took(r.duration_ms));
  return r.described;
}

export function paintStep(li: HTMLElement, r: StepRow, busy: boolean, now: number): void {
  const shown = shownState(r);
  setAttr(li, 'data-state', shown);
  setHtml(qs(li, '.step-glyph'), icon(GLYPH[shown]));
  setText(qs(li, '.step-title'), r.title);
  setText(qs(li, '.step-command'), r.command ?? '');
  const line = meta(r, shown, now);
  const m = qs(li, '.step-meta');
  setText(m, line);
  setAttr(m, 'title', line || null);
  const chip = qs(li, '.step-state');
  setText(chip, shown === 'found' ? F.state : (B.state[shown] ?? shown));
  setAttr(chip, 'data-tone', TONE[shown]);
  const act = qs<HTMLButtonElement>(li, '.step-act');
  const running = shown === 'running';
  const label = running ? (r.serves ? B.stop : B.cancel) : B.start;
  setText(qs(act, '.step-act-label'), label);
  const glyph = running ? 'stop' : 'play';
  const svg = act.querySelector('svg');
  if (svg?.dataset.glyph !== glyph) {
    const holder = document.createElement('span');
    holder.innerHTML = icon(glyph);
    const fresh = holder.firstElementChild as SVGElement;
    fresh.dataset.glyph = glyph;
    if (svg) svg.replaceWith(fresh);
    else act.prepend(fresh);
  }
  setAttr(act, 'data-act', running ? 'cancel' : 'start');
  setAttr(act, 'aria-label', running ? (r.serves ? B.stopLabel : B.cancelLabel(r.title)) : B.startLabel(r.title));
  const can = running || (!busy && r.offered && !r.blocked && !r.unready && shown !== 'waiting');
  if (act.disabled === can) act.disabled = !can;
}

export function machineLine(m: Overview['machine']): string {
  if (!m) return B.machineNone;
  const parts = Object.entries(m.needs).map(([name, n]) => {
    const words = (n.found ?? '').split(/\s+/).map((w) => w.replace(/^v(?=\d)/, ''));
    const version = words.find((w) => /^\d+\.\d+/.test(w)) ?? n.found ?? '';
    return `${B.needs[name] ?? name} ${n.ok ? (n.path ? F.at(version, n.path) : version) : B.missing}`.trim();
  });
  return B.machine(ago(m.probed_at), parts.join(', '));
}
