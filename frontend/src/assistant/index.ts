import '../styles/assistant.css';
import { engine } from '../engine';
import { errorText } from '../shell/format';
import { esc, qs, setAttr, setText } from '../shell/dom';
import { icon } from '../icons';
import { all, find, run } from '../shell/commands';
import { activeProvider, watchProviders } from '../providers';
import type { ProvidersView } from '../providers';

const OWN = new Set(['window.palette', 'window.menu', 'agents.assistant']);
const KEEP = 60;
const WAIT_MS = 180000;

export const A = {
  label: 'Assistant',
  off: "The assistant is off. Turn it on in Preferences, Providers, then ask it here in words: it runs FormAnything's own commands for you.",
  turnOn: 'Open Preferences, Providers',
  noModel: (name: string) => `${name} has no model chosen yet. Choose one in Preferences, Providers.`,
  using: (name: string, model: string) => `${name} · ${model}`,
  ask: 'Ask the assistant to do something in FormAnything',
  send: 'Send',
  working: 'Working',
  ran: (title: string) => `Ran ${title}.`,
  blocked: (title: string, why: string) => `${title} is not possible now: ${why}`,
  unknown: (id: string) => `There is no command ${id}.`,
  you: 'You',
  it: 'Assistant',
  step: 'Command',
};

interface Turn {
  conversation: string | null;
  text: string;
  calls: { id: string; command: string }[];
}

function commandList(): { id: string; title: string; detail: string; blocked: string }[] {
  return all()
    .filter((c) => !OWN.has(c.id) && !c.hidden?.())
    .map((c) => ({ id: c.id, title: c.title(), detail: c.detail?.() ?? '', blocked: c.blocked?.() ?? '' }));
}

function runOne(id: string): string {
  const cmd = find(id);
  if (!cmd || OWN.has(id) || cmd.hidden?.()) return A.unknown(id);
  const why = cmd.blocked?.() ?? '';
  if (why) return A.blocked(cmd.title(), why);
  run(id);
  return A.ran(cmd.title());
}

export function mountAssistant(host: HTMLElement, openPrefs: () => void): () => void {
  host.innerHTML = `
    <div class="fa-assist">
      <div class="fa-assist-head"><span class="fa-assist-glyph">${icon('assistant')}</span><span class="fa-assist-using"></span></div>
      <div class="fa-assist-off" hidden><p></p><button class="btn" type="button">${esc(A.turnOn)}</button></div>
      <ol class="fa-assist-log" aria-live="polite"></ol>
      <form class="fa-assist-ask">
        <input class="input" type="text" autocomplete="off" spellcheck="true" aria-label="${esc(A.ask)}" placeholder="${esc(A.ask)}">
        <button class="btn primary" type="submit">${icon('send')}<span>${esc(A.send)}</span></button>
      </form>
      <p class="fa-assist-state" role="status"></p>
    </div>`;
  const using = qs(host, '.fa-assist-using');
  const off = qs(host, '.fa-assist-off');
  const log = qs(host, '.fa-assist-log');
  const form = qs<HTMLFormElement>(host, '.fa-assist-ask');
  const input = qs<HTMLInputElement>(form, 'input');
  const send = qs<HTMLButtonElement>(form, 'button');
  const state = qs(host, '.fa-assist-state');
  let ready = false;
  let busy = false;

  setText(qs(off, 'p'), A.off);
  qs(off, 'button').addEventListener('click', openPrefs);

  const add = (who: 'you' | 'it' | 'step', text: string, bad = false) => {
    if (!text) return;
    const li = document.createElement('li');
    li.className = `fa-assist-${who}`;
    if (bad) li.dataset.tone = 'down';
    li.innerHTML = '<span class="fa-assist-who"></span><span class="fa-assist-text"></span>';
    setText(qs(li, '.fa-assist-who'), who === 'you' ? A.you : who === 'it' ? A.it : A.step);
    setText(qs(li, '.fa-assist-text'), text);
    log.append(li);
    while (log.children.length > KEEP) log.firstElementChild?.remove();
    log.scrollTop = log.scrollHeight;
  };

  const paintReady = () => {
    const can = ready && !busy;
    input.disabled = !ready;
    send.disabled = !can;
    setAttr(form, 'aria-busy', busy ? 'true' : null);
    setText(state, busy ? A.working : '');
  };

  const paint = (view: ProvidersView) => {
    const p = activeProvider(view);
    const on = view.assistant.enabled;
    off.hidden = on;
    setText(using, !p ? '' : p.model ? A.using(p.name, p.model) : A.noModel(p.name));
    ready = on && !!p?.model;
    paintReady();
  };

  const ask = async (question: string) => {
    busy = true;
    paintReady();
    add('you', question);
    try {
      let turn = await engine.post<Turn>('/api/assistant/ask', { question, commands: commandList() }, WAIT_MS);
      for (;;) {
        add('it', turn.text);
        if (!turn.conversation || !turn.calls.length) break;
        const results = turn.calls.map((c) => {
          const said = runOne(c.command);
          add('step', said);
          return { id: c.id, text: said };
        });
        await new Promise((done) => requestAnimationFrame(done));
        turn = await engine.post<Turn>('/api/assistant/answer', { conversation: turn.conversation, results }, WAIT_MS);
      }
    } catch (err) {
      add('it', errorText(err), true);
    } finally {
      busy = false;
      paintReady();
    }
  };

  form.addEventListener('submit', (ev) => {
    ev.preventDefault();
    const question = input.value.trim();
    if (!question || busy || !ready) return;
    input.value = '';
    void ask(question);
  });
  paintReady();
  return watchProviders(paint);
}
