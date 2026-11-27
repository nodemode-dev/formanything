import './home.css';
import { esc, icon, qs, setAttr, setHtml, setText, S, VERSION } from '../../shell';
import type { EngineStatus, PaneDef, ShellContext } from '../../shell';
import { mountStart } from './start';
import { mountRecent } from './recent';

const H = S.home;

function note(s: EngineStatus): { tone: string; glyph: string; text: string } {
  if (s.state === 'wait') return { tone: 'wait', glyph: 'wait', text: H.asking };
  if (s.state === 'down') return { tone: 'down', glyph: 'error', text: s.detail ? `${s.detail} ${H.startIt}` : H.startIt };
  if (s.version !== VERSION) return { tone: 'down', glyph: 'error', text: H.differ(VERSION, s.version) };
  return { tone: 'up', glyph: 'check', text: H.agree(VERSION) };
}

function render(el: HTMLElement, address: string): void {
  el.innerHTML = `
    <div class="pane-page home">
      <header class="home-head">
        <img class="home-mark" src="/mark.png" width="56" height="56" alt="" decoding="sync">
        <div class="home-title">
          <h1>FormAnything</h1>
          <p class="muted">${esc(H.tagline)}</p>
        </div>
        <span class="chip" data-tone="accent">${esc(H.version(VERSION))}</span>
      </header>
      <section class="card home-start" aria-labelledby="home-start"></section>
      <section class="card home-recent" aria-labelledby="home-recent"></section>
      <section class="card" aria-labelledby="home-engine">
        <div class="card-head">${icon('engine')}<h2 id="home-engine">${esc(H.engineTitle)}</h2><span class="chip home-chip" data-tone="wait" data-field="chip">${esc(H.state.wait)}</span></div>
        <dl class="kv">
          <dt>${esc(H.rows.state)}</dt><dd data-field="state">${esc(H.state.wait)}</dd>
          <dt>${esc(H.rows.address)}</dt><dd class="mono">${esc(address)}</dd>
          <dt>${esc(H.rows.version)}</dt><dd data-field="version" data-empty>${esc(S.common.notKnown)}</dd>
          <dt>${esc(H.rows.app)}</dt><dd data-field="app" data-empty>${esc(S.common.notKnown)}</dd>
        </dl>
        <p class="note" data-tone="wait" data-field="note"><span class="note-glyph">${icon('wait')}</span><span class="note-text"></span></p>
      </section>
    </div>`;
}

function paint(el: HTMLElement, s: EngineStatus): void {
  const chip = qs(el, '[data-field="chip"]');
  setAttr(chip, 'data-tone', s.state);
  setText(chip, H.state[s.state]);
  setText(qs(el, '[data-field="state"]'), H.state[s.state]);
  const version = qs(el, '[data-field="version"]');
  setText(version, s.version || (s.state === 'wait' ? S.common.notKnown : S.common.none));
  setAttr(version, 'data-empty', s.version ? null : '');
  const app = qs(el, '[data-field="app"]');
  setText(app, s.app || (s.state === 'wait' ? S.common.notKnown : S.common.none));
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
    mountStart(qs(el, '.home-start'), ctx);
    const offRecent = mountRecent(qs(el, '.home-recent'), ctx);
    const offEngine = ctx.engine.watch((s) => paint(el, s));
    return () => {
      offRecent();
      offEngine();
    };
  },
};
