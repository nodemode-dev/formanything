import '../styles/missed.css';
import { esc, qs, setAttr, setText } from './dom';
import { patchList } from './keyed';
import { errorText } from './format';
import type { ShellContext } from './types';

interface Missed {
  id: string;
  operation: string;
  title?: string;
  ask?: string;
  why?: string;
  who?: string;
  project?: string;
  project_name?: string;
  arguments?: Record<string, unknown>;
  at: number;
  state: 'missed' | 'allowed' | 'gone';
  until: number;
}
interface Listing { missed?: Missed[]; count?: number; hold?: number }

const M = {
  sign: (n: number) => (n === 1 ? '1 missed question' : `${n} missed questions`),
  signTitle: 'Questions an agent asked while nobody answered in time. Nothing was run. Open them to allow one when it asks again.',
  title: 'Missed questions',
  lead: 'An agent asked these while nobody answered within two minutes, so nothing was run and the agent was told you did not answer. It may ask again once.',
  allow: 'Allow when it asks again',
  allowSays: 'Allow runs this exact step once if the same program asks again within 30 minutes.',
  dismiss: 'Dismiss',
  close: 'Close',
  none: 'No missed questions. When a question waits two minutes with no answer, it is kept here until the engine stops.',
  asking: (who: string, project: string) => (project ? `${who}, in ${project}` : who),
  someone: 'An agent',
  missed: 'Missed',
  waiting: 'Allowed once',
  gone: 'Done',
  goneSays: 'Dismissed, used or asked again and answered. It leaves this list when you close it.',
  until: (t: string) => `Waiting for it to ask again, until ${t}. Used once, then gone.`,
  when: (t: string) => `Asked at ${t}`,
  failed: 'FormAnything could not send that. Try again.',
  attention: (n: number) => (n === 1 ? 'A question is waiting' : `${n} questions are waiting`),
};
function clock(seconds: number): string {
  return new Date(seconds * 1000).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
}

function argsLine(args: Record<string, unknown> | undefined): string {
  const rows = Object.entries(args ?? {});
  return rows.map(([k, v]) => `${k} ${typeof v === 'string' ? v : JSON.stringify(v)}`).join(' · ');
}

class Card {
  readonly root: HTMLDialogElement;
  private readonly list: HTMLUListElement;
  private readonly empty: HTMLElement;
  private readonly error: HTMLElement;
  private busy = false;
  private shown: Missed[] = [];

  constructor(private readonly ctx: ShellContext, private readonly reread: () => Promise<void>) {
    const d = document.createElement('dialog');
    d.className = 'fa-missed';
    setAttr(d, 'aria-labelledby', 'fa-missed-title');
    d.innerHTML = `
      <div class="fa-missed-box">
        <div class="fa-missed-head"><h2 id="fa-missed-title">${esc(M.title)}</h2><button class="btn ghost" type="button" data-act="close">${esc(M.close)}</button></div>
        <p class="fa-missed-lead">${esc(M.lead)}</p>
        <ul class="fa-missed-list" aria-labelledby="fa-missed-title"></ul>
        <p class="fa-missed-none">${esc(M.none)}</p>
        <p class="fa-missed-error" role="alert"></p>
      </div>`;
    this.list = qs<HTMLUListElement>(d, '.fa-missed-list');
    this.empty = qs(d, '.fa-missed-none');
    this.error = qs(d, '.fa-missed-error');
    qs(d, '[data-act="close"]').addEventListener('click', () => d.close());
    d.addEventListener('close', () => this.paint(this.shown.filter((r) => r.state !== 'gone')));
    d.addEventListener('click', (e) => {
      if (e.target === d) d.close();
    });
    document.body.append(d);
    this.root = d;
  }

  open(): void {
    setText(this.error, '');
    if (!this.root.open) this.root.showModal();
  }

  paint(given: Missed[]): void {
    const live = new Set(given.map((r) => r.id));
    const kept = this.root.open ? this.shown.filter((r) => !live.has(r.id)).map((r) => ({ ...r, state: 'gone' as const })) : [];
    const rows = [...given, ...kept].sort((a, b) => a.at - b.at);
    this.shown = rows;
    patchList(this.list, rows, {
      key: (r) => r.id,
      create: (r) => this.row(r),
      update: (el, r) => this.fill(el, r),
    });
    this.empty.classList.toggle('is-quiet', rows.length > 0);
    this.list.classList.toggle('is-quiet', rows.length === 0);
  }

  private row(r: Missed): HTMLElement {
    const li = document.createElement('li');
    li.className = 'fa-missed-row';
    li.innerHTML = `
      <div class="fa-missed-top"><span class="fa-missed-who"></span><span class="chip fa-missed-state"></span></div>
      <p class="fa-missed-ask"></p>
      <p class="fa-missed-why"></p>
      <p class="fa-missed-args"></p>
      <div class="fa-missed-acts">
        <button class="btn" type="button" data-act="allow">${esc(M.allow)}</button>
        <button class="btn ghost" type="button" data-act="dismiss">${esc(M.dismiss)}</button>
        <span class="fa-missed-says"></span>
      </div>`;
    qs(li, '[data-act="allow"]').addEventListener('click', () => void this.send('/api/missed/allow', li.dataset.key ?? r.id));
    qs(li, '[data-act="dismiss"]').addEventListener('click', () => void this.send('/api/missed/dismiss', li.dataset.key ?? r.id));
    return li;
  }

  private fill(li: HTMLElement, r: Missed): void {
    setText(qs(li, '.fa-missed-who'), M.asking(r.who || M.someone, r.project_name || r.project || ''));
    const chip = qs(li, '.fa-missed-state');
    setText(chip, r.state === 'gone' ? M.gone : r.state === 'allowed' ? M.waiting : M.missed);
    setAttr(chip, 'data-tone', r.state === 'gone' ? null : r.state === 'allowed' ? 'accent' : 'wait');
    setText(qs(li, '.fa-missed-ask'), r.ask || r.title || r.operation);
    setText(qs(li, '.fa-missed-why'), r.why ?? '');
    const args = argsLine(r.arguments);
    setText(qs(li, '.fa-missed-args'), args);
    setAttr(qs(li, '.fa-missed-args'), 'title', args || null);
    const allow = qs<HTMLButtonElement>(li, '[data-act="allow"]');
    allow.disabled = r.state !== 'missed';
    qs<HTMLButtonElement>(li, '[data-act="dismiss"]').disabled = r.state === 'gone';
    setText(qs(li, '.fa-missed-says'), r.state === 'gone' ? M.goneSays : r.state === 'allowed' ? M.until(clock(r.until)) : `${M.when(clock(r.at))}. ${M.allowSays}`);
    li.dataset.state = r.state;
  }

  private async send(path: string, id: string): Promise<void> {
    if (this.busy) return;
    this.busy = true;
    setText(this.error, '');
    try {
      await this.ctx.engine.post(path, { id });
    } catch (err) {
      setText(this.error, errorText(err) || M.failed);
    } finally {
      this.busy = false;
      await this.reread();
    }
  }
}

function attention(): (waiting: number) => void {
  let base = '';
  let prefix = '';
  let applying = false;
  const titleEl = (): HTMLTitleElement => {
    let t = document.querySelector('title');
    if (!t) {
      t = document.createElement('title');
      document.head.append(t);
    }
    return t;
  };
  const apply = () => {
    applying = true;
    const want = prefix ? `${prefix} · ${base}` : base;
    if (document.title !== want) document.title = want;
    applying = false;
  };
  new MutationObserver(() => {
    if (applying) return;
    const now = document.title;
    base = prefix && now.startsWith(`${prefix} · `) ? now.slice(prefix.length + 3) : now;
    if (prefix && !now.startsWith(`${prefix} · `)) apply();
  }).observe(titleEl(), { childList: true, characterData: true, subtree: true });
  base = document.title;
  const away = () => document.hidden || !document.hasFocus();
  const clear = () => {
    if (!prefix) return;
    prefix = '';
    apply();
  };
  window.addEventListener('focus', clear);
  document.addEventListener('visibilitychange', () => {
    if (!document.hidden && document.hasFocus()) clear();
  });
  return (waiting: number) => {
    if (waiting < 1) {
      clear();
      return;
    }
    if (!away()) return;
    prefix = M.attention(waiting);
    apply();
  };
}

export function mountMissed(ctx: ShellContext): void {
  const bar = document.querySelector('.fa-status');
  const sign = document.createElement('button');
  sign.type = 'button';
  sign.className = 'item fa-missed-line is-empty';
  sign.dataset.status = 'missed';
  sign.tabIndex = -1;
  setAttr(sign, 'aria-hidden', 'true');
  sign.innerHTML = '<span class="dot"></span><span class="label"></span>';
  const after = bar?.querySelector('[data-status="trust"]') ?? bar?.querySelector('[data-status="address"]');
  if (after) after.after(sign);
  else bar?.append(sign);
  let reading = false;
  let again = false;
  const card = new Card(ctx, () => read());
  const paint = (rows: Missed[]) => {
    const n = rows.length;
    setText(qs(sign, '.label'), n ? M.sign(n) : '');
    setAttr(sign, 'title', n ? M.signTitle : null);
    sign.classList.toggle('is-empty', n === 0);
    sign.tabIndex = n ? 0 : -1;
    setAttr(sign, 'aria-hidden', n ? null : 'true');
    card.paint(rows);
  };
  async function read(): Promise<void> {
    if (reading) {
      again = true;
      return;
    }
    reading = true;
    try {
      const got = await ctx.engine.get<Listing>('/api/missed');
      paint(Array.isArray(got?.missed) ? got.missed : []);
    } catch {
      return;
    } finally {
      reading = false;
      if (again) {
        again = false;
        void read();
      }
    }
  }
  sign.addEventListener('click', () => card.open());
  const call = attention();
  let waiting = 0;
  ctx.live.on(ctx.live.opened, () => {
    void read();
    void ctx.engine.read<{ pending?: unknown[] }>('/api/consent/pending').then((got) => call((waiting = got?.pending?.length ?? 0)), () => undefined);
  });
  ctx.live.on('missed', () => void read());
  ctx.live.on('consent', (event) => {
    if (event.name === 'consent.asked') call(++waiting);
    else if (event.name === 'consent.answered') call((waiting = Math.max(0, waiting - 1)));
  });
  void read();
}
