import './home.css';
import { esc, icon, mark, qs, setAttr, setHtml, setText, VERSION } from '../../shell';
import type { EngineStatus, PaneDef, ShellContext } from '../../shell';

const STATE_TEXT: Record<EngineStatus['state'], string> = {
  wait: 'Checking',
  up: 'Reachable',
  down: 'Not reachable',
};

function note(s: EngineStatus): { tone: string; glyph: string; text: string } {
  if (s.state === 'wait') return { tone: 'wait', glyph: 'wait', text: 'Asking the engine for its health.' };
  if (s.state === 'down') {
    const start = 'Start it with ./formanything from the repository folder; this page updates on its own.';
    return { tone: 'down', glyph: 'error', text: s.detail ? `${s.detail} ${start}` : start };
  }
  if (s.version !== VERSION) {
    return { tone: 'down', glyph: 'error', text: `The window is ${VERSION} and the engine is ${s.version}. Start both from the same folder.` };
  }
  return { tone: 'up', glyph: 'check', text: `The window and the engine are both ${VERSION}.` };
}

function render(el: HTMLElement, address: string): void {
  el.innerHTML = `
    <div class="pane-page home">
      <header class="home-head">
        <span class="home-mark">${mark()}</span>
        <div class="home-title">
          <h1>FormAnything</h1>
          <p class="muted">The Form family's app studio.</p>
        </div>
        <span class="chip" data-tone="accent">Version ${esc(VERSION)}</span>
      </header>
      <section class="card" aria-labelledby="home-engine">
        <div class="card-head">${icon('engine')}<h2 id="home-engine">Engine</h2><span class="chip home-chip" data-tone="wait" data-field="chip">${STATE_TEXT.wait}</span></div>
        <dl class="kv">
          <dt>State</dt><dd data-field="state">${STATE_TEXT.wait}</dd>
          <dt>Address</dt><dd class="mono">${esc(address)}</dd>
          <dt>Engine version</dt><dd data-field="version" data-empty>Not known yet</dd>
          <dt>Answers as</dt><dd data-field="app" data-empty>Not known yet</dd>
        </dl>
        <p class="note" data-tone="wait" data-field="note"><span class="note-glyph">${icon('wait')}</span><span class="note-text"></span></p>
      </section>
      <section class="card" aria-labelledby="home-build">
        <div class="card-head">${icon('panes')}<h2 id="home-build">In this build</h2></div>
        <p>FormAnything makes a new Form app from a working template, checks it against the Form App Contract, builds it and submits it to the registry. This first build is the window and the engine it talks to. Making, checking, building and submitting an app arrive with the engine's operations, each as its own pane.</p>
      </section>
    </div>`;
}

function paint(el: HTMLElement, s: EngineStatus): void {
  const chip = qs(el, '[data-field="chip"]');
  setAttr(chip, 'data-tone', s.state);
  setText(chip, STATE_TEXT[s.state]);
  setText(qs(el, '[data-field="state"]'), STATE_TEXT[s.state]);
  const version = qs(el, '[data-field="version"]');
  setText(version, s.version || (s.state === 'wait' ? 'Not known yet' : 'None'));
  setAttr(version, 'data-empty', s.version ? null : '');
  const app = qs(el, '[data-field="app"]');
  setText(app, s.app || (s.state === 'wait' ? 'Not known yet' : 'None'));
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
    return ctx.engine.watch((s) => paint(el, s));
  },
};
