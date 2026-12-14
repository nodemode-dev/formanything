import { qs, esc, setAttr, setText } from './dom';
import { icon } from '../icons';
import { glyph } from '../workspace/glyphs';
import { markStepAgent, STEP_PANES } from '../workspace';
import type { PaneDef, PaneGroup, ShellContext } from './types';
import { onPopout } from './panes';

interface Row {
  id: string;
  panes: string[];
  title: string;
  art: string;
  group: 'studio' | 'learn' | 'foot';
  count?: boolean;
  args?: Record<string, unknown>;
}

const HELP_SECTION = 'the-command-palette-and-keys';
const IDEAS_SOON_MS = 400;

const ROWS: Row[] = [
  { id: 'home', panes: ['home'], title: 'Home', art: icon('home'), group: 'studio' },
  { id: 'ideas', panes: ['idea'], title: 'Ideas', art: glyph('ideas'), group: 'studio', count: true },
  { id: 'projects', panes: ['projects', 'home'], title: 'Projects', art: glyph('projects'), group: 'studio', count: true },
  { id: 'family', panes: ['family'], title: 'Family', art: icon('family'), group: 'studio' },
  { id: 'docs', panes: ['docs'], title: 'Docs', art: icon('docs'), group: 'learn' },
  { id: 'prefs', panes: ['prefs'], title: 'Preferences', art: icon('prefs'), group: 'foot' },
  { id: 'help', panes: ['docs'], title: 'Help', art: glyph('help'), group: 'foot', args: { section: HELP_SECTION } },
];

const navs = new Map<string, HTMLButtonElement>();
let has: (id: string) => boolean = () => false;

const STEPS_FROM = 30;

export function paneGroup(def: PaneDef): PaneGroup {
  if (def.group) return def.group;
  return def.order >= STEPS_FROM ? 'steps' : 'studio';
}

function target(row: Row): string {
  return row.panes.find((p) => has(p)) ?? '';
}

function rowOf(pane: string): string {
  if (pane === 'family') return 'family';
  if (STEP_PANES.has(pane) || pane === 'projects') return 'projects';
  return ROWS.find((r) => r.id !== 'help' && r.panes[0] === pane)?.id ?? '';
}

export function buildSidebar(ctx: ShellContext, open: (id: string, args?: Record<string, unknown>) => void): void {
  has = ctx.hasPane;
  for (const row of ROWS) {
    const nav = qs(document, `.fa-side-group[data-group="${row.group}"] .fa-side-nav`);
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'fa-nav';
    btn.dataset.nav = row.id;
    btn.title = row.title;
    btn.innerHTML = `${row.art}<span class="label">${esc(row.title)}</span>${row.count ? '<span class="cnt"></span>' : ''}`;
    btn.addEventListener('click', () => {
      const pane = target(row);
      if (pane) open(pane, row.args);
    });
    navs.set(row.id, btn);
    nav.append(btn);
  }
  onPopout((id, open) => setAttr(navs.get(id) ?? null, 'aria-expanded', open ? 'true' : null));
  countProjects(ctx);
  countIdeas(ctx);
}

function setCount(id: string, n: number | null): void {
  setText(navs.get(id)?.querySelector('.cnt') ?? null, n === null ? '' : String(n));
}

function countProjects(ctx: ShellContext): void {
  ctx.projects.watch((s) => setCount('projects', s.state === 'ready' ? s.list.length : null));
}

function countIdeas(ctx: ShellContext): void {
  let timer = 0;
  const read = (): void => {
    void ctx.engine
      .get<{ ideas?: unknown }>('/api/ideas')
      .then((got) => setCount('ideas', Array.isArray(got.ideas) ? got.ideas.length : null))
      .catch(() => undefined);
  };
  const soon = (): void => {
    window.clearTimeout(timer);
    timer = window.setTimeout(read, IDEAS_SOON_MS);
  };
  ctx.engine.watch((s) => {
    if (s.state === 'up') soon();
  });
  ctx.live.on('idea', soon);
  ctx.live.on(ctx.live.opened, soon);
}

export function markAgent(id: string, text: string): void {
  const at = id && text ? rowOf(id) : '';
  for (const [key, btn] of navs) {
    const here = key === at;
    setAttr(btn, 'data-agent', here ? '' : null);
    const label = btn.querySelector('.label')?.textContent ?? '';
    setAttr(btn, 'title', here ? `${label} · ${text}` : label);
  }
  markStepAgent(id, text);
}

export function markCurrent(id: string): void {
  const at = rowOf(id);
  for (const [key, btn] of navs) setAttr(btn, 'aria-current', key === at ? 'page' : null);
}
