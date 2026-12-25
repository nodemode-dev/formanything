import '../styles/approval.css';
import { esc, qs, setAttr, setText } from './dom';
import { mountMissed } from './missed';
import type { ShellContext } from './types';

export interface Ask {
  id: string;
  who?: string;
  project_name?: string;
  project?: string;
  program?: string;
  ask?: string;
  why?: string;
  offers?: string[];
  fixed?: string;
  title?: string;
  tool?: string;
  target?: string;
  summary?: string;
  arguments?: Record<string, unknown>;
  expires?: number;
}
interface Pending { windows?: number; pending?: Ask[] }
export interface Trust { project: string; name: string; program: string; title: string; folder: string; given: number; in_force: boolean }
interface Trusts { trusts?: Trust[] }
type Choice = 'deny' | 'once' | 'always';
const SETTLE_MS = 600;

export const A = {
  asking: (who: string, project: string) => (project ? `${who} is asking, in ${project}` : `${who} is asking`),
  someone: 'An agent',
  count: (n: number) => `1 of ${n} waiting`,
  why: 'Why it asks:',
  deny: 'Deny',
  once: 'Allow once',
  always: 'Always allow in this project',
  denySays: 'Do not run it. The agent is told no.',
  onceSays: 'Run it this one time. Ask again next time.',
  alwaysSays: (program: string, project: string) => `Run ${program}'s steps in ${project} without asking, until you take it back in Preferences.`,
  stillAsks: 'Making a new app, Submit, and stopping a build it did not start still ask.',
  notOffered: {
    new_app: 'This kind of step asks every time, so Always allow is not offered.',
    submit: 'This kind of step asks every time, so Always allow is not offered.',
    others_build: 'This kind of step asks every time, so Always allow is not offered.',
    outside: 'Always allow is only for an agent in the FormAnything dock, in the project its tab was opened in.',
    no_project: 'Always allow needs the dock tab to be opened in one of your projects.',
    other_project: 'This reaches beyond the project the tab was opened in, so it asks every time.',
  } as Record<string, string>,
  more: 'More about this',
  less: 'Less about this',
  step: 'Step',
  tool: 'Tool',
  on: 'On',
  given: 'Given',
  line: (programs: string[], project: string) => `${programs.join(' and ')} trusted in ${project}`,
  lineTitle: (project: string) => `These programs run steps in ${project} without asking. Open Preferences to take it back.`,
  failed: 'FormAnything could not send the answer. Try again.',
};

function shown(value: unknown): string {
  if (typeof value === 'string') return value;
  if (value === null || value === undefined) return '';
  return String(value);
}

class Question {
  private readonly root: HTMLDialogElement;
  private queue: Ask[] = [];
  private current = '';
  private busy = false;
  private timer = 0;
  private settling = 0;

  constructor(private readonly ctx: ShellContext) {
    const d = document.createElement('dialog');
    d.className = 'ft-consent fa-ask';
    setAttr(d, 'aria-labelledby', 'fa-ask-who');
    setAttr(d, 'aria-describedby', 'fa-ask-what');
    d.innerHTML = `
      <div class="fa-ask-box">
        <p class="fa-ask-count"></p>
        <h2 class="fa-ask-who" id="fa-ask-who"></h2>
        <div class="fa-ask-what" id="fa-ask-what"><p class="fa-ask-ask"></p><p class="fa-ask-why"><span class="fa-ask-why-label">${esc(A.why)}</span> <span class="fa-ask-why-text"></span></p></div>
        <div class="fa-ask-choices">
          <div class="fa-ask-choice"><button class="btn lg" type="button" data-choice="deny">${esc(A.deny)}</button><span class="fa-ask-says">${esc(A.denySays)}</span></div>
          <div class="fa-ask-choice"><button class="btn lg" type="button" data-choice="once">${esc(A.once)}</button><span class="fa-ask-says">${esc(A.onceSays)}</span></div>
          <div class="fa-ask-choice" data-slot="always"><button class="btn lg" type="button" data-choice="always">${esc(A.always)}</button><span class="fa-ask-says" data-says="always"></span></div>
        </div>
        <p class="fa-ask-error" role="alert"></p>
        <button class="fa-ask-toggle" type="button" aria-expanded="true" aria-controls="fa-ask-more">${esc(A.less)}</button>
        <div class="fa-ask-more" id="fa-ask-more" role="group" aria-label="${esc(A.given)}" tabindex="0">
          <dl class="fa-ask-facts"><dt>${esc(A.step)}</dt><dd data-fact="title"></dd><dt>${esc(A.tool)}</dt><dd data-fact="tool"></dd><dt>${esc(A.on)}</dt><dd data-fact="target"></dd></dl>
          <p class="fa-ask-summary"></p>
          <dl class="fa-ask-args"></dl>
        </div>
      </div>`;
    for (const b of d.querySelectorAll<HTMLButtonElement>('[data-choice]')) b.addEventListener('click', () => void this.pick(b.dataset.choice as Choice));
    const toggle = qs<HTMLButtonElement>(d, '.fa-ask-toggle');
    toggle.addEventListener('click', () => {
      const open = toggle.getAttribute('aria-expanded') !== 'true';
      setAttr(toggle, 'aria-expanded', String(open));
      setText(toggle, open ? A.less : A.more);
      qs(d, '.fa-ask-more').hidden = !open;
    });
    d.addEventListener('cancel', (e) => {
      e.preventDefault();
      void this.pick('deny');
    });
    window.addEventListener('keydown', (e) => {
      if (!d.open) return;
      e.stopPropagation();
      if (e.key !== 'Escape') return;
      e.preventDefault();
      void this.pick('deny');
    }, true);
    document.body.append(d);
    this.root = d;
  }

  set(asks: Ask[]): void {
    const now = Date.now() / 1000;
    this.queue = asks.filter((r) => typeof r.id === 'string' && (r.expires === undefined || r.expires > now));
    this.paint();
  }

  drop(id: string): void {
    const before = this.queue.length;
    this.queue = this.queue.filter((r) => r.id !== id);
    if (this.queue.length !== before) this.paint();
  }

  private paint(): void {
    window.clearTimeout(this.timer);
    const d = this.root;
    const r = this.queue[0];
    if (!r) {
      this.current = '';
      if (d.open) d.close();
      return;
    }
    const next = Math.min(...this.queue.map((x) => x.expires ?? Infinity));
    if (Number.isFinite(next)) this.timer = window.setTimeout(() => this.set(this.queue), Math.max(50, next * 1000 - Date.now()));
    const count = qs(d, '.fa-ask-count');
    setText(count, A.count(this.queue.length));
    count.classList.toggle('is-one', this.queue.length < 2);
    if (r.id === this.current && d.open) return;
    this.current = r.id;
    const project = r.project_name ?? '';
    setText(qs(d, '.fa-ask-who'), A.asking(r.who || A.someone, project));
    setText(qs(d, '.fa-ask-ask'), r.ask || r.title || '');
    setText(qs(d, '.fa-ask-why-text'), r.why ?? '');
    const offers = r.offers ?? ['deny', 'once'];
    const always = qs<HTMLButtonElement>(d, '[data-choice="always"]');
    const offered = offers.includes('always');
    always.hidden = !offered;
    const program = (r.who ?? '').replace(/ in the dock$/, '');
    setText(qs(d, '[data-says="always"]'), offered ? `${A.alwaysSays(program, project)} ${A.stillAsks}` : (A.notOffered[r.fixed ?? ''] ?? A.notOffered.outside));
    setText(qs(d, '[data-fact="title"]'), r.title ?? '');
    setText(qs(d, '[data-fact="tool"]'), r.tool ?? '');
    setText(qs(d, '[data-fact="target"]'), r.target ?? '');
    setText(qs(d, '.fa-ask-summary'), r.summary ?? '');
    const args = qs(d, '.fa-ask-args');
    const rows = Object.entries(r.arguments ?? {});
    while (args.children.length < rows.length * 2) args.append(document.createElement('dt'), document.createElement('dd'));
    Array.from(args.children).forEach((node, i) => {
      const row = rows[Math.floor(i / 2)];
      (node as HTMLElement).hidden = !row;
      setText(node, row ? (i % 2 ? shown(row[1]) : row[0]) : '');
    });
    setText(qs(d, '.fa-ask-error'), '');
    const yes = d.querySelectorAll<HTMLButtonElement>('[data-choice="once"], [data-choice="always"]');
    for (const b of yes) b.disabled = true;
    window.clearTimeout(this.settling);
    this.settling = window.setTimeout(() => {
      for (const b of yes) b.disabled = false;
    }, SETTLE_MS);
    if (!d.open) d.showModal();
    for (const part of ['.fa-ask-box', '.fa-ask-more']) qs(d, part).scrollTop = 0;
    qs<HTMLButtonElement>(d, '[data-choice="deny"]').focus();
  }

  private async pick(choice: Choice): Promise<void> {
    const r = this.queue[0];
    if (!r || this.busy || (choice === 'always' && !(r.offers ?? []).includes('always'))) return;
    this.busy = true;
    try {
      await this.ctx.engine.post('/api/consent/answer', { id: r.id, answer: choice === 'once' ? 'allow' : choice });
      this.drop(r.id);
    } catch {
      setText(qs(this.root, '.fa-ask-error'), A.failed);
    } finally {
      this.busy = false;
    }
  }
}

function trustLine(ctx: ShellContext): () => void {
  const bar = document.querySelector('.fa-status');
  const item = document.createElement('button');
  item.type = 'button';
  item.className = 'item fa-trust-line';
  item.dataset.status = 'trust';
  item.innerHTML = '<span class="dot"></span><span class="label"></span>';
  item.classList.add('is-empty');
  const after = bar?.querySelector('[data-status="address"]');
  if (after) after.after(item);
  else bar?.append(item);
  let all: Trust[] = [];
  const paint = () => {
    const p = ctx.projects.current();
    const mine = p ? all.filter((t) => t.project === p.id && t.in_force) : [];
    const name = p?.name ?? p?.id ?? '';
    const text = mine.length ? A.line(mine.map((t) => t.title), name) : '';
    setText(qs(item, '.label'), text);
    setAttr(item, 'title', text ? A.lineTitle(name) : null);
    item.classList.toggle('is-empty', !text);
    item.tabIndex = text ? 0 : -1;
    setAttr(item, 'aria-hidden', text ? null : 'true');
  };
  const read = async () => {
    try {
      all = (await ctx.engine.get<Trusts>('/api/trust')).trusts ?? [];
    } catch {
      return;
    }
    paint();
  };
  item.addEventListener('click', () => {
    ctx.openPane('prefs');
    requestAnimationFrame(() => document.querySelector('.prefs-card[data-section="trust"]')?.scrollIntoView({ block: 'nearest' }));
  });
  const offs = [ctx.projects.watch(paint), ctx.live.on('trust', () => void read()), ctx.live.on(ctx.live.opened, () => void read()), ctx.live.on('projects', () => void read())];
  void read();
  return () => offs.forEach((off) => off());
}

export function mountApprovals(ctx: ShellContext): void {
  const q = new Question(ctx);
  let reading = false;
  let again = false;
  const read = async (): Promise<void> => {
    if (reading) {
      again = true;
      return;
    }
    reading = true;
    try {
      const got = await ctx.engine.read<Pending>('/api/consent/pending');
      q.set(Array.isArray(got?.pending) ? got.pending : []);
    } catch {
      return;
    } finally {
      reading = false;
      if (again) {
        again = false;
        void read();
      }
    }
  };
  ctx.live.on(ctx.live.opened, () => void read());
  ctx.live.on('consent', (event) => {
    const d = event.data as { id?: unknown } | null;
    if (event.name === 'consent.answered' && typeof d?.id === 'string') q.drop(d.id);
    else if (event.name === 'consent.asked') void read();
  });
  trustLine(ctx);
  mountMissed(ctx);
}
