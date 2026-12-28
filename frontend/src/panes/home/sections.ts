import { ago, esc, icon, patchList, qs, setAttr, setText } from '../../shell';
import type { KeyedSpec, Project, ProjectsState, ShellContext } from '../../shell';
import { FAMILY, familyArt, forgetIcons, paintIcon } from './art';
import { actOn, cardSpec } from './cards';
import { HI } from './strings';
import { I } from '../idea/strings';

export const RECENT_CARDS = 3;
const IDEA_CARDS = 3;
const REFRESH_MS = 300;

const SKEL_PROJECT = `<div class="rcard-banner"><span class="rcard-icon"></span></div><div class="rcard-body"><div class="rcard-title"><b>&nbsp;</b><small>&nbsp;</small></div><div class="rcard-meta"><span class="mono">&nbsp;</span><span>&nbsp;</span></div><div class="rcard-acts"><span class="btn primary sm">&nbsp;</span></div></div>`;
const SKEL_IDEA = `<div class="home-idea-head"><span class="home-idea-glyph"></span><b>&nbsp;</b></div><p class="home-idea-words">&nbsp;</p><div class="rcard-meta"><span class="chip home-idea-state">&nbsp;</span><span>&nbsp;</span></div><div class="rcard-acts"><span class="btn sm">&nbsp;</span></div>`;

function skeletons(n: number, idea: boolean): string {
  return Array.from({ length: n }, () => `<div class="rcard home-skel${idea ? ' home-idea' : ''}" aria-hidden="true">${idea ? SKEL_IDEA : SKEL_PROJECT}</div>`).join('');
}

export function recentHtml(): string {
  return `
    <section class="home-recent" aria-labelledby="home-recent-title">
      <div class="home-section-head"><h3 id="home-recent-title">${esc(HI.recent)}</h3><button class="btn sm" type="button" data-act="all-projects">${esc(HI.seeAll)}</button></div>
      <div class="home-cards" data-state="loading" aria-busy="true">${skeletons(RECENT_CARDS, false)}<p class="home-cards-note" role="status"></p></div>
    </section>`;
}

export function ideasHtml(): string {
  return `
    <section class="home-ideas" aria-labelledby="home-ideas-title">
      <div class="home-section-head"><h3 id="home-ideas-title">${esc(HI.ideas)}</h3><button class="btn sm" type="button" data-act="all-ideas">${esc(HI.seeAll)}</button></div>
      <div class="home-cards home-idea-cards" data-state="loading" aria-busy="true">${skeletons(IDEA_CARDS, true)}<p class="home-cards-note" role="status"></p></div>
    </section>`;
}

export function familyHtml(): string {
  return `
    <section class="home-family" aria-labelledby="home-family-title">
      <div class="home-section-head"><h3 id="home-family-title">${esc(HI.family)}</h3><span class="home-note">${esc(HI.familyNote)}</span></div>
      <div class="home-apps">${FAMILY.map((a) => `<button class="home-app" type="button" data-app="${esc(a.id)}" aria-label="${esc(HI.familyLabel(a.name, a.blurb))}"><span class="app-icon" aria-hidden="true">${familyArt(a.id)}</span><span class="home-app-text"><span class="home-app-name">${esc(a.name)}</span><small>${esc(a.blurb)}</small></span></button>`).join('')}</div>
    </section>`;
}

function gridState(grid: HTMLElement, state: 'loading' | 'empty' | 'error' | 'ready', text: string): void {
  setAttr(grid, 'data-state', state);
  setAttr(grid, 'aria-busy', state === 'loading' ? 'true' : 'false');
  setText(qs(grid, '.home-cards-note'), text);
}

export function mountRecent(box: HTMLElement, ctx: ShellContext): () => void {
  const grid = qs(box, '.home-cards');
  const spec = cardSpec(ctx);
  let shown: Project[] = [];
  let note = '';

  function paint(s: ProjectsState): void {
    shown = s.list.slice(0, RECENT_CARDS);
    patchList(grid, shown, spec);
    if (s.state === 'loading') gridState(grid, 'loading', HI.recentLoading);
    else if (s.state === 'error' && !shown.length) gridState(grid, 'error', s.error);
    else if (!shown.length) gridState(grid, 'empty', HI.recentEmpty);
    else gridState(grid, 'ready', note);
  }

  const acts = {
    error(text: string) {
      note = text;
      if (grid.dataset.state === 'ready') setText(qs(grid, '.home-cards-note'), text);
    },
    after(what: 'open' | 'forget', _p: Project, next: Project | undefined) {
      if (what !== 'forget') return;
      const card = next ? grid.querySelector<HTMLElement>(`.home-card[data-key="${CSS.escape(next.id)}"]`) : null;
      (card ?? box.closest('.home-body')?.querySelector<HTMLElement>('[data-act="new"]'))?.focus();
    },
  };

  grid.addEventListener('click', (ev) => {
    const card = (ev.target as HTMLElement).closest<HTMLElement>('.home-card');
    if (!card?.dataset.key) return;
    const btn = (ev.target as HTMLElement).closest<HTMLButtonElement>('button[data-act]');
    const what = btn ? (btn.dataset.act as 'open' | 'forget') : 'open';
    void actOn(ctx, shown, card.dataset.key, what, acts);
  });
  grid.addEventListener('keydown', (ev) => {
    const card = ev.target as HTMLElement;
    if (!card.classList.contains('home-card') || !card.dataset.key || (ev.key !== 'Enter' && ev.key !== ' ')) return;
    ev.preventDefault();
    void actOn(ctx, shown, card.dataset.key, 'open', acts);
  });

  const offIcon = ctx.live.on('icon', () => {
    forgetIcons();
    for (const card of grid.querySelectorAll<HTMLElement>('.home-card[data-key]')) {
      const p = shown.find((x) => x.id === card.dataset.key);
      if (p) paintIcon(qs(card, '.home-card-icon'), ctx, p, true);
    }
  });
  const offProjects = ctx.projects.watch(paint);
  return () => {
    offProjects();
    offIcon();
  };
}

interface Rounds {
  current: number;
  total: number;
  done: number;
}

interface IdeaRow {
  idea: string;
  words: string;
  name: string;
  kind: string;
  state: 'draft' | 'settled';
  project: string | null;
  updated_at: string | null;
  items?: Array<{ state: string }>;
  rounds?: Rounds;
}

function ideaName(b: IdeaRow): string {
  if (b.name) return b.name;
  const words = b.words.replace(/\s+/g, ' ').trim();
  return words ? (words.length > 60 ? `${words.slice(0, 59)}…` : words) : '';
}

export function mountIdeaCards(box: HTMLElement, ctx: ShellContext): () => void {
  const grid = qs(box, '.home-cards');
  let loaded = false;
  let timer = 0;

  const spec: KeyedSpec<IdeaRow> = {
    key: (b) => b.idea,
    create: () => {
      const card = document.createElement('article');
      card.className = 'rcard home-card home-idea';
      card.tabIndex = 0;
      card.innerHTML = `
        <div class="home-idea-head"><span class="home-idea-glyph" aria-hidden="true">${icon('idea')}</span><b class="home-card-name"></b></div>
        <p class="home-idea-words"></p>
        <div class="rcard-meta"><span class="chip home-idea-state"></span><span class="home-idea-round"></span><span class="home-card-when"></span></div>
        <div class="rcard-acts"><button class="btn sm home-card-open" type="button" data-act="open">${esc(HI.ideaOpen)}</button></div>`;
      return card;
    },
    update: (card, b) => {
      const name = ideaName(b) || b.idea;
      setText(qs(card, '.home-card-name'), name);
      setText(qs(card, '.home-idea-words'), b.name ? b.words.replace(/\s+/g, ' ').trim() : '');
      const chip = qs(card, '.home-idea-state');
      setText(chip, I.state[b.state]);
      setAttr(chip, 'data-tone', b.state === 'settled' ? 'up' : 'accent');
      const todo = (b.items ?? []).filter((i) => i.state !== 'done' && i.state !== 'proposed').length;
      const r = b.rounds;
      setText(qs(card, '.home-idea-round'), r && r.total > 1 ? HI.ideaRound(Math.max(1, r.current), r.total) : HI.ideaThings(todo));
      setText(qs(card, '.home-card-when'), ago(b.updated_at));
      setAttr(qs(card, '.home-card-open'), 'aria-label', HI.ideaOpenLabel(name));
    },
  };

  async function load(): Promise<void> {
    try {
      const got = await ctx.engine.get<{ ideas?: IdeaRow[] }>('/api/ideas');
      const list = (Array.isArray(got.ideas) ? got.ideas : [])
        .filter((b) => !b.project)
        .sort((a, b) => String(b.updated_at ?? '').localeCompare(String(a.updated_at ?? '')))
        .slice(0, IDEA_CARDS);
      loaded = true;
      patchList(grid, list, spec);
      gridState(grid, list.length ? 'ready' : 'empty', list.length ? '' : HI.ideasEmpty);
    } catch (err) {
      if (loaded) return;
      gridState(grid, 'error', err instanceof Error ? err.message : String(err));
    }
  }

  function refresh(): void {
    window.clearTimeout(timer);
    timer = window.setTimeout(() => void load(), REFRESH_MS);
  }

  function open(card: HTMLElement | null): void {
    if (card?.dataset.key) ctx.openPane('idea', { idea: card.dataset.key, from: 'home' });
  }

  grid.addEventListener('click', (ev) => open((ev.target as HTMLElement).closest<HTMLElement>('.home-card')));
  grid.addEventListener('keydown', (ev) => {
    const card = ev.target as HTMLElement;
    if (!card.classList.contains('home-card') || (ev.key !== 'Enter' && ev.key !== ' ')) return;
    ev.preventDefault();
    open(card);
  });

  const offLive = ctx.live.on('idea', refresh);
  const offOpened = ctx.live.on(ctx.live.opened, refresh);
  const offEngine = ctx.engine.watch((s) => {
    if (s.state === 'up') void load();
  });
  const offProjects = ctx.projects.watch(refresh);
  return () => {
    window.clearTimeout(timer);
    offLive();
    offOpened();
    offEngine();
    offProjects();
  };
}

export function mountFamily(box: HTMLElement, ctx: ShellContext): void {
  box.addEventListener('click', (ev) => {
    const tile = (ev.target as HTMLElement).closest<HTMLElement>('.home-app');
    if (tile?.dataset.app) ctx.openPane('family', { app: tile.dataset.app, from: 'home' });
  });
}
