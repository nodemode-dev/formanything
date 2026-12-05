import './home-page.css';
import { esc, icon, qs, setAttr, setHtml, setText, S, VERSION } from '../../shell';
import type { EngineStatus, PaneDef, ShellContext } from '../../shell';
import { heroHtml, mountHero } from './hero';
import { familyHtml, ideasHtml, mountFamily, mountIdeaCards, mountRecent, recentHtml } from './sections';
import { HI } from './strings';

const H = S.home;

function note(s: EngineStatus): { tone: string; glyph: string; text: string } {
  if (s.state === 'wait') return { tone: 'wait', glyph: 'wait', text: H.asking };
  if (s.state === 'down') return { tone: 'down', glyph: 'error', text: s.detail ? `${s.detail} ${H.startIt}` : H.startIt };
  if (s.version !== VERSION) return { tone: 'down', glyph: 'error', text: H.differ(VERSION, s.version) };
  return { tone: 'up', glyph: 'check', text: H.agree(VERSION) };
}

function render(el: HTMLElement, address: string): void {
  el.innerHTML = `
    <div class="pane-fill home-pane">
      <div class="home-body">
        <header class="home-hello">
          <h1 data-field="greeting">${esc(HI.greeting(new Date().getHours()))}</h1>
          <p>${esc(HI.lead)}</p>
        </header>
        ${heroHtml()}
        ${recentHtml()}
        ${ideasHtml()}
        ${familyHtml()}
        <footer class="home-engine" aria-labelledby="home-engine">
          <h2 class="sr-only" id="home-engine">${esc(H.engineTitle)}</h2>
          <span class="chip home-chip" data-tone="wait" data-field="chip">${esc(H.state.wait)}</span>
          <span class="home-engine-text"><span data-field="version" data-empty>${esc(S.common.notKnown)}</span> · <span class="mono">${esc(address)}</span> · <span data-field="app" data-empty>${esc(S.common.notKnown)}</span></span>
          <p class="note" data-tone="wait" data-field="note"><span class="note-glyph">${icon('wait')}</span><span class="note-text"></span></p>
        </footer>
      </div>
    </div>`;
}

function paint(el: HTMLElement, s: EngineStatus): void {
  const chip = qs(el, '[data-field="chip"]');
  setAttr(chip, 'data-tone', s.state);
  setText(chip, H.state[s.state]);
  const version = qs(el, '[data-field="version"]');
  setText(version, s.version ? `${H.rows.version} ${s.version}` : s.state === 'wait' ? S.common.notKnown : S.common.none);
  setAttr(version, 'data-empty', s.version ? null : '');
  const app = qs(el, '[data-field="app"]');
  setText(app, s.app ? `${H.rows.app} ${s.app}` : s.state === 'wait' ? S.common.notKnown : S.common.none);
  setAttr(app, 'data-empty', s.app ? null : '');
  const n = note(s);
  const box = qs(el, '[data-field="note"]');
  setAttr(box, 'data-tone', n.tone);
  setHtml(qs(box, '.note-glyph'), icon(n.glyph));
  setText(qs(box, '.note-text'), n.text);
}

export const pane: PaneDef = {
  id: 'home',
  title: 'Home',
  icon: 'home',
  order: 0,
  mount(el: HTMLElement, ctx: ShellContext) {
    render(el, ctx.engine.address());
    const offHero = mountHero(qs(el, '.home-start'), ctx);
    const offRecent = mountRecent(qs(el, '.home-recent'), ctx);
    const offIdeas = mountIdeaCards(qs(el, '.home-ideas'), ctx);
    mountFamily(qs(el, '.home-family'), ctx);
    el.addEventListener('click', (ev) => {
      const act = (ev.target as HTMLElement).closest<HTMLElement>('[data-act="all-projects"], [data-act="all-ideas"]');
      if (act) ctx.openPane(act.dataset.act === 'all-ideas' ? 'idea' : 'projects', { from: 'home' });
    });
    const greet = qs(el, '[data-field="greeting"]');
    const offOpen = ctx.onOpen('home', () => setText(greet, HI.greeting(new Date().getHours())));
    const offEngine = ctx.engine.watch((s) => paint(el, s));
    return () => {
      offHero();
      offRecent();
      offIdeas();
      offOpen();
      offEngine();
    };
  },
};
