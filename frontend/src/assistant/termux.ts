import { ask, bridge } from '../shell/android';
import { esc, qs, setText } from '../shell/dom';

export const TX = {
  label: 'Termux agents',
  lead: 'Claude Code, Codex, OpenCode and Grok Build run on this device inside Termux. Each one that Termux has gets a Start button here and opens in a Termux session.',
  checking: 'Asking Termux which agents it has.',
  none: 'Termux answered, and none of Claude Code, Codex, OpenCode or Grok Build is installed in it. Install one inside Termux (for example pkg install nodejs, then npm install -g @anthropic-ai/claude-code), then Check again.',
  noTermux: 'Termux is not installed. Install it from F-Droid or GitHub, then come back.',
  steps: 'Termux needs two things set once:',
  allow: 'Allow running commands in Termux',
  again: 'Check again',
  start: (label: string) => `Start ${label}`,
  started: (label: string) => `${label} opened in Termux.`,
  failed: (label: string) => `Termux did not start ${label}.`,
  noBridge: 'This window is not inside the FormAnything app for Android.',
};

interface State {
  installed: boolean;
  permitted: boolean;
  answered: boolean;
  agents: { id: string; program: string; label: string }[];
  steps: string[];
  note: string;
}

export function mountTermux(host: HTMLElement): void {
  host.innerHTML = `
    <div class="fa-assist fa-termux">
      <p class="fa-termux-lead">${esc(TX.lead)}</p>
      <p class="fa-termux-said" role="status"></p>
      <ol class="fa-termux-steps" hidden></ol>
      <div class="fa-termux-act"><button class="btn" type="button" data-act="allow" hidden>${esc(TX.allow)}</button><button class="btn" type="button" data-act="again">${esc(TX.again)}</button></div>
      <ul class="fa-termux-agents"></ul>
    </div>`;
  const said = qs(host, '.fa-termux-said');
  const steps = qs<HTMLOListElement>(host, '.fa-termux-steps');
  const allow = qs<HTMLButtonElement>(host, '[data-act="allow"]');
  const again = qs<HTMLButtonElement>(host, '[data-act="again"]');
  const list = qs<HTMLUListElement>(host, '.fa-termux-agents');
  const b = bridge();

  const paint = (st: State | null) => {
    if (!st) {
      setText(said, b ? TX.checking : TX.noBridge);
      return;
    }
    const text = !st.installed ? TX.noTermux : st.note || (st.answered && !st.agents.length ? TX.none : '');
    setText(said, text);
    steps.hidden = !st.installed || !st.steps.length;
    steps.replaceChildren(...st.steps.map((line) => {
      const li = document.createElement('li');
      li.textContent = line;
      return li;
    }));
    allow.hidden = !st.installed || st.permitted;
    list.replaceChildren(...st.agents.map((a) => {
      const li = document.createElement('li');
      const go = document.createElement('button');
      go.type = 'button';
      go.className = 'btn';
      go.textContent = TX.start(a.label);
      go.addEventListener('click', () => {
        if (!b) return;
        void ask((t) => b.termuxStart(t, a.id)).then((ok) => setText(said, ok ? TX.started(a.label) : TX.failed(a.label)));
      });
      li.append(go);
      return li;
    }));
  };

  const probe = () => {
    paint(null);
    if (!b) return;
    void ask((t) => b.termuxProbe(t)).then((text) => {
      try {
        paint(JSON.parse(text) as State);
      } catch {
        paint({ installed: true, permitted: true, answered: false, agents: [], steps: [], note: TX.failed('the check') });
      }
    });
  };
  allow.addEventListener('click', () => {
    if (b) void ask((t) => b.termuxAllow(t)).then(probe);
  });
  again.addEventListener('click', probe);
  probe();
}
