import { esc, qs, setAttr, setText } from '../shell/dom';
import { icon } from '../icons';
import { guide, watchGuide } from '../guide/store';
import type { Path } from '../guide/store';
import type { Project, ShellContext } from '../shell';
import type { StepId, StepState } from './api';
import { STEPS, stepOfPane } from './steps';
import type { Step } from './steps';
import { W } from './strings';
import { glyph } from './glyphs';

interface IconRead {
  set?: boolean;
  small?: string;
}

const overrides = new Map<StepId, StepState>();
const agentText = new Map<string, string>();
let repaint: () => void = () => undefined;

export function markStep(step: StepId, state: StepState | null): void {
  if (state) overrides.set(step, state);
  else overrides.delete(step);
  repaint();
}

export function markStepAgent(pane: string, text: string): void {
  agentText.clear();
  if (pane && text) agentText.set(pane, text);
  repaint();
}

function combine(states: string[]): StepState {
  const real = states.filter((s) => s && s !== 'none' && s !== 'unknown');
  if (!real.length) return 'none';
  if (real.includes('failed')) return 'failed';
  if (real.includes('stuck')) return 'stuck';
  if (real.every((s) => s === 'done')) return 'done';
  if (real.includes('doing') || real.includes('done')) return 'doing';
  if (real.includes('todo')) return 'todo';
  if (real.includes('blocked')) return 'blocked';
  return 'none';
}

function itemsState(data: Path): string {
  if (!data.brief) return 'none';
  const round = typeof data.brief.round === 'number' && data.brief.round >= 1 ? data.brief.round : 1;
  const items = data.items.filter((i) => i.state !== 'proposed' && (typeof i.round === 'number' ? i.round : 1) === round);
  if (!items.length) return 'todo';
  if (items.every((i) => i.state === 'done')) return 'done';
  if (items.some((i) => i.state === 'stuck')) return 'stuck';
  return items.some((i) => i.state === 'doing' || i.state === 'done') ? 'doing' : 'todo';
}

function stepState(step: Step, data: Path | null): StepState {
  const forced = overrides.get(step.id);
  if (forced) return forced;
  if (!data) return 'none';
  return combine(step.stages.map((key) => (key === 'items' ? itemsState(data) : data.stages.find((s) => s.key === key)?.state ?? 'none')));
}

function stepHtml(s: Step): string {
  const cls = s.id === 'submit' ? 'btn primary lg ws-submit' : 'tbtn ws-tbtn';
  return `<button type="button" class="${cls}" data-step="${s.id}" data-pane="${s.pane}" aria-pressed="false">${s.id === 'submit' ? glyph('upload') : icon(s.icon)}<span class="label">${esc(s.title)}</span><span class="state-dot ws-dot" data-state="none" aria-hidden="true"></span></button>`;
}

const TONE: Record<StepState, string | null> = { none: null, todo: null, doing: 'accent', done: 'up', failed: 'down', stuck: 'down', blocked: 'wait' };

export function mountToolbar(bar: HTMLElement, ctx: ShellContext, open: (step: Step) => void): (pane: string) => void {
  const steps = STEPS.filter((s) => s.id !== 'submit');
  const submit = STEPS.find((s) => s.id === 'submit');
  bar.innerHTML = `
    <div class="ws-chipbox">
      <button type="button" class="ws-chip" aria-haspopup="menu" aria-expanded="false" title="${esc(W.chipTitle)}">
        <span class="ws-chip-icon"><img alt="" width="22" height="22" decoding="sync" hidden>${glyph('app')}</span>
        <span class="ws-chip-name">${esc(W.noProject)}</span>
        <span class="kind ws-kind" data-empty></span>
        ${glyph('chevron-down')}
      </button>
      <div class="menu ws-menu" role="menu" hidden>
        <div class="ws-menu-group" role="group" aria-label="${esc(W.switchTo)}"><div class="menu-head">${esc(W.switchTo)}</div><div class="ws-menu-list"></div><p class="ws-menu-none">${esc(W.noOthers)}</p></div>
        <div class="menu-sep"></div>
        <button type="button" role="menuitem" class="menu-item ws-menu-item" data-act="all">${glyph('projects')}<span class="menu-label">${esc(W.allProjects)}</span></button>
        <button type="button" role="menuitem" class="menu-item ws-menu-item" data-act="open">${icon('folder-open')}<span class="menu-label">${esc(W.openFolder)}</span></button>
        <button type="button" role="menuitem" class="menu-item ws-menu-item" data-act="new">${icon('new')}<span class="menu-label">${esc(W.newApp)}</span></button>
        <div class="menu-sep"></div>
        <button type="button" role="menuitem" class="menu-item ws-menu-item" data-act="close">${glyph('close')}<span class="menu-label">${esc(W.close)}</span></button>
      </div>
    </div>
    <span class="ws-vsep" aria-hidden="true"></span>
    <nav class="ws-steps" aria-label="${esc(W.steps)}">${steps.map(stepHtml).join('')}</nav>
    <span class="ws-spacer"></span>
    ${submit ? stepHtml(submit) : ''}`;

  const chip = qs<HTMLButtonElement>(bar, '.ws-chip');
  const menu = qs(bar, '.ws-menu');
  const list = qs(menu, '.ws-menu-list');
  const img = qs<HTMLImageElement>(chip, 'img');
  const buttons = Array.from(bar.querySelectorAll<HTMLButtonElement>('[data-step]'));
  let shown: Project | null = null;
  let iconToken = 0;
  let activePane = '';

  for (const b of buttons) b.addEventListener('click', () => {
    const s = STEPS.find((x) => x.id === b.dataset.step);
    if (s) open(s);
  });

  function setMenu(on: boolean): void {
    if (menu.hidden !== !on) menu.hidden = !on;
    setAttr(chip, 'aria-expanded', on ? 'true' : 'false');
    if (on) menu.querySelector<HTMLElement>('.ws-menu-item')?.focus();
  }
  chip.addEventListener('click', () => setMenu(menu.hidden === true));
  document.addEventListener('pointerdown', (e) => {
    if (!menu.hidden && !(e.target as Element).closest('.ws-chipbox')) setMenu(false);
  });
  menu.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      e.stopPropagation();
      setMenu(false);
      chip.focus();
      return;
    }
    if (e.key !== 'ArrowDown' && e.key !== 'ArrowUp') return;
    e.preventDefault();
    const items = Array.from(menu.querySelectorAll<HTMLButtonElement>('.ws-menu-item:not([disabled])'));
    const at = items.indexOf(document.activeElement as HTMLButtonElement);
    items[(at + (e.key === 'ArrowDown' ? 1 : items.length - 1)) % items.length]?.focus();
  });
  menu.addEventListener('click', (e) => {
    const btn = (e.target as Element).closest<HTMLButtonElement>('.ws-menu-item');
    if (!btn) return;
    setMenu(false);
    const act = btn.dataset.act;
    if (act === 'switch') {
      const p = ctx.projects.state().list.find((x) => x.id === btn.dataset.id);
      if (p) void ctx.projects.open(p.path).catch(() => undefined);
    } else if (act === 'all') ctx.openPane(ctx.hasPane('projects') ? 'projects' : 'home');
    else if (act === 'open') ctx.commands.run('project.open');
    else if (act === 'new') ctx.commands.run('project.new');
    else if (act === 'close') ctx.projects.close();
  });

  async function readIcon(p: Project | null): Promise<void> {
    const mine = ++iconToken;
    let src = '';
    if (p && p.exists) {
      try {
        const got = await ctx.engine.get<IconRead>(`/api/projects/${encodeURIComponent(p.id)}/icon`);
        src = got.set && typeof got.small === 'string' ? got.small : '';
      } catch {
        src = '';
      }
    }
    if (mine !== iconToken) return;
    if (src && img.getAttribute('src') !== src) img.src = src;
    if (img.hidden !== !src) img.hidden = !src;
    setAttr(chip, 'data-icon', src ? '' : null);
  }

  function paintProject(): void {
    const s = ctx.projects.state();
    const p = s.list.find((x) => x.id === s.currentId) ?? null;
    const changed = (p?.id ?? '') !== (shown?.id ?? '');
    shown = p;
    setText(qs(chip, '.ws-chip-name'), p ? p.name : W.noProject);
    setAttr(chip, 'data-none', p ? null : '');
    const kind = qs(chip, '.ws-kind');
    setText(kind, p?.kind ?? '');
    setAttr(kind, 'data-empty', p?.kind ? null : '');
    setAttr(chip, 'title', p ? `${p.name} · ${p.path}` : W.chipTitle);
    const others = s.list.filter((x) => x.id !== s.currentId).slice(0, 8);
    const want = others.map((x) => x.id).join('\n');
    if (list.dataset.ids !== want) {
      list.dataset.ids = want;
      list.replaceChildren(...others.map((x) => {
        const b = document.createElement('button');
        b.type = 'button';
        b.className = 'menu-item ws-menu-item';
        b.setAttribute('role', 'menuitem');
        b.dataset.act = 'switch';
        b.dataset.id = x.id;
        b.innerHTML = `${glyph('app')}<span class="menu-label"></span><span class="menu-keys"></span>`;
        setText(qs(b, '.menu-label'), x.name);
        setText(qs(b, '.menu-keys'), x.exists ? x.kind ?? '' : W.missing);
        b.disabled = !x.exists;
        return b;
      }));
    }
    const none = qs(menu, '.ws-menu-none');
    if (none.hidden !== others.length > 0) none.hidden = others.length > 0;
    qs<HTMLButtonElement>(menu, '[data-act="close"]').disabled = !p;
    if (changed) void readIcon(p);
  }

  function paintSteps(): void {
    const data = guide.id ? guide.data : null;
    for (const b of buttons) {
      const s = STEPS.find((x) => x.id === b.dataset.step);
      if (!s) continue;
      const state = stepState(s, data);
      const dot = qs(b, '.ws-dot');
      setAttr(dot, 'data-state', state);
      setAttr(dot, 'data-tone', TONE[state]);
      const mark = agentText.get(s.pane) ?? '';
      setAttr(b, 'data-agent', mark ? '' : null);
      const said = W.stepTitle(s.title, W.states[state] ?? '');
      setAttr(b, 'title', mark ? W.agentHere(said, mark) : said);
      const here = stepOfPane(activePane)?.id === s.id || (s.id === 'brief' && activePane === 'brief');
      setAttr(b, 'aria-pressed', here ? 'true' : 'false');
    }
  }

  repaint = paintSteps;
  ctx.projects.watch(paintProject);
  ctx.live.on('icon', () => void readIcon(shown));
  ctx.live.on('build.ended', () => void readIcon(shown));
  watchGuide(ctx, paintSteps);
  paintSteps();
  return (pane: string) => {
    activePane = pane;
    paintSteps();
    setMenu(false);
  };
}
