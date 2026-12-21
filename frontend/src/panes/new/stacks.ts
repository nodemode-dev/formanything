import { esc, qs, setText } from '../../shell';
import type { ShellContext } from '../../shell';
import { NB } from './strings';

const K = NB.kit;
const SUGGEST_MS = 500;

interface Stack {
  id: string;
  name: string;
  summary: string;
}

interface StacksAnswer {
  stacks?: Stack[];
  default?: string;
}

export interface StackPick {
  id(): string;
  name(): string;
  load(): void;
  about(text: string, kind: string): void;
  reset(): void;
  stop(): void;
}

export function stackPickHtml(): string {
  return `<div class="field new-wide new-kit" data-field="stack">
    <span class="new-kit-label" id="new-stack-label">${esc(K.label)}</span>
    <div class="segbar" role="radiogroup" aria-labelledby="new-stack-label" aria-describedby="new-stack-hint new-stack-why">${K.first
      .map(([id, name], i) => `<button type="button" role="radio" data-value="${id}" aria-checked="${i === 0}" tabindex="${i === 0 ? 0 : -1}">${esc(name)}</button>`)
      .join('')}</div>
    <div class="field-hint new-kit-hint" id="new-stack-hint">${esc(K.hint)}</div>
    <div class="new-kit-why" id="new-stack-why"><span role="status">${esc(K.whyEmpty)}</span><button class="btn" type="button" data-act="kit" hidden></button></div>
  </div>`;
}

export function mountStackPick(el: HTMLElement, ctx: ShellContext, changed: () => void): StackPick {
  const box = qs(el, '.new-kit');
  const hint = qs(box, '.new-kit-hint');
  const why = qs(box, '.new-kit-why span');
  const use = qs<HTMLButtonElement>(box, '[data-act="kit"]');
  const buttons = Array.from(box.querySelectorAll<HTMLButtonElement>('.segbar > button'));
  let stacks: Stack[] = [];
  let start = buttons[0].dataset.value ?? '';
  let chosen = start;
  let touched = false;
  let offered = '';
  let ticket = 0;
  let timer = 0;
  let asked = '';

  const nameOf = (id: string): string => stacks.find((s) => s.id === id)?.name ?? buttons.find((b) => b.dataset.value === id)?.textContent ?? id;

  const paint = (): void => {
    for (const btn of buttons) {
      const on = btn.dataset.value === chosen;
      if (btn.getAttribute('aria-checked') !== String(on)) btn.setAttribute('aria-checked', String(on));
      btn.tabIndex = on ? 0 : -1;
      btn.disabled = stacks.length > 0 && !stacks.some((s) => s.id === btn.dataset.value);
    }
    setText(hint, stacks.find((s) => s.id === chosen)?.summary ?? K.hint);
    use.hidden = !offered || offered === chosen;
    if (offered) setText(use, K.use(nameOf(offered)));
  };

  const choose = (id: string, byHand: boolean): void => {
    if (byHand) touched = true;
    if (chosen === id) return;
    chosen = id;
    paint();
    changed();
  };

  box.addEventListener('click', (ev) => {
    const btn = (ev.target as Element).closest<HTMLButtonElement>('button');
    if (btn === use) {
      choose(offered, true);
      buttons.find((b) => b.dataset.value === chosen)?.focus();
    } else if (btn?.dataset.value) choose(btn.dataset.value, true);
  });
  box.addEventListener('keydown', (ev) => {
    const step: Record<string, number> = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 };
    const open = buttons.filter((b) => !b.disabled);
    const at = open.indexOf(ev.target as HTMLButtonElement);
    if (at < 0 || !(ev.key in step)) return;
    ev.preventDefault();
    const next = open[(at + step[ev.key] + open.length) % open.length];
    next.focus();
    choose(next.dataset.value ?? chosen, true);
  });

  const ask = async (text: string, kind: string, mine: number): Promise<void> => {
    try {
      const said = await ctx.engine.post<{ id: string; why: string }>('/api/stacks/suggest', { text, kind });
      if (mine !== ticket || !buttons.some((b) => b.dataset.value === said.id && !b.disabled)) return;
      offered = said.id;
      setText(why, said.why);
      why.title = said.why;
      if (!touched) choose(said.id, false);
      paint();
    } catch {
      if (mine === ticket) asked = '';
    }
  };

  const forget = (): void => {
    ticket++;
    window.clearTimeout(timer);
    asked = '';
    offered = '';
    setText(why, K.whyEmpty);
    why.title = '';
    if (!touched) choose(start, false);
    paint();
  };

  return {
    id: () => chosen,
    name: () => nameOf(chosen),
    load() {
      if (stacks.length) return;
      void ctx.engine.get<StacksAnswer>('/api/stacks').then((got) => {
        stacks = Array.isArray(got.stacks) ? got.stacks : [];
        if (got.default && buttons.some((b) => b.dataset.value === got.default)) start = got.default;
        paint();
      }).catch(() => undefined);
    },
    about(text, kind) {
      const key = `${text}\n${kind}`;
      if (key === asked) return;
      if (!text && !kind) {
        if (asked) forget();
        return;
      }
      asked = key;
      const mine = ++ticket;
      window.clearTimeout(timer);
      timer = window.setTimeout(() => void ask(text, kind, mine), SUGGEST_MS);
    },
    reset() {
      touched = false;
      forget();
    },
    stop() {
      ticket++;
      window.clearTimeout(timer);
    },
  };
}
