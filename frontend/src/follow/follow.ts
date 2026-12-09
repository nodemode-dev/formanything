import { icon } from '../icons';
import { engine } from '../engine';
import { qs, setAttr, setText } from '../shell/dom';
import { activePane, hasPane, onPaneChange, paneTitle } from '../shell/panes';
import { markAgent } from '../shell/sidebar';
import { keyText } from '../shell/commands';
import { announce } from '../shell/announce';
import type { Command, Keys } from '../shell/commands';
import type { ShellContext } from '../shell/types';
import type { LiveEvent } from '../shell/live';
import { F } from './strings';
import './follow.css';

const SETTLE_MS = 350;
const HOLD_MS = 2500;
const TYPED_MS = 4000;
const CHOSE_MS = 5000;
const LINGER_MS = 8000;
const BACKLOG_S = 600;
const KEPT = 40;
export const FOLLOW_KEY: Keys = { alt: true, shift: true, code: 'KeyF', label: 'F' };

const EDITABLE = 'input:not([type="checkbox"]):not([type="radio"]):not([type="button"]):not([type="submit"]):not([type="range"]), textarea, select, [contenteditable]:not([contenteditable="false"])';
const TERMINAL = '.ft-term';
const BLOCKING = 'dialog[open]:not(.ft-consent), .ft-tour:not([hidden]), .fa-palette-root:not([hidden])';

interface Call {
  id: string;
  operation: string;
  pane: string;
  doing: string;
  who: string;
  project: string;
  binds: boolean;
  started: number;
  ended: number;
  waiting: string;
}

interface Fields {
  id?: unknown;
  operation?: unknown;
  pane?: unknown;
  doing?: unknown;
  who?: unknown;
  title?: unknown;
  project?: unknown;
  bindsProject?: unknown;
  type?: unknown;
  at?: unknown;
}

const text = (v: unknown): string => (typeof v === 'string' ? v : '');

export interface Activity {
  id: string;
  who: string;
  doing: string;
  pane: string;
  project: string;
  at: number;
  state: 'working' | 'waiting' | 'done';
}

export interface Follow {
  commands(): Command[];
  watch(cb: (rows: Activity[]) => void): () => void;
}

export function mountFollow(ctx: ShellContext): Follow {
  const calls = new Map<string, Call>();
  const watchers = new Set<(rows: Activity[]) => void>();
  const activity = (): Activity[] => {
    const wall = Date.now() - performance.now();
    return [...calls.values()]
      .sort((a, b) => b.started - a.started)
      .map((c) => ({ id: c.id, who: c.who, doing: c.doing, pane: c.pane, project: c.project, at: wall + c.started, state: c.ended ? 'done' : c.waiting ? 'waiting' : 'working' }));
  };
  let on = true;
  let typed = -Infinity;
  let chose = -Infinity;
  let movedAt = -Infinity;
  let moving = false;
  let held = '';
  let moveTimer = 0;
  let lingerTimer = 0;

  const bar = qs(document, '.fa-status');
  const root = document.createElement('span');
  root.className = 'item fa-follow';
  root.dataset.status = 'follow';
  root.dataset.state = 'idle';
  const toggle = document.createElement('button');
  toggle.type = 'button';
  toggle.className = 'fa-follow-toggle';
  toggle.innerHTML = `${icon('follow')}<span class="label"></span>`;
  setText(toggle.querySelector('.label'), F.toggle);
  const what = document.createElement('button');
  what.type = 'button';
  what.className = 'fa-follow-what';
  what.disabled = true;
  what.innerHTML = `<span class="go">${icon('arrow')}</span><span class="text"></span>`;
  root.append(toggle, what);
  bar.insertBefore(root, bar.querySelector('[data-status="version"]'));

  const note = document.createElement('div');
  note.className = 'fa-follow-here';
  note.setAttribute('aria-hidden', 'true');
  note.innerHTML = '<span class="dot"></span><span class="text"></span>';
  qs(document, '.fa-main').append(note);

  const now = (): number => performance.now();
  const lingering = (c: Call): boolean => c.ended === 0 || now() - c.ended < LINGER_MS;

  const current = (): Call | null => {
    let newestActive: Call | null = null;
    let newest: Call | null = null;
    for (const c of calls.values()) {
      if (c.ended === 0 && (!newestActive || c.started >= newestActive.started)) newestActive = c;
      if (!newest || c.started >= newest.started) newest = c;
    }
    if (newestActive) return newestActive;
    return newest && lingering(newest) ? newest : null;
  };

  const elsewhere = (c: Call): boolean => c.binds && !!c.project && c.project !== (ctx.projects.state().currentId || '');

  const reason = (c: Call): string => {
    if (!on) return F.heldOff;
    if (elsewhere(c)) return F.heldProject;
    if (document.querySelector(BLOCKING)) return F.heldDialog;
    const at = document.activeElement;
    const field = at instanceof Element && at.closest(EDITABLE) !== null;
    if (field && at.closest('.fa-main')) return F.heldTyping;
    if ((field || (at instanceof Element && at.closest(TERMINAL))) && now() - typed < TYPED_MS) return F.heldTyping;
    if (now() - chose < CHOSE_MS) return F.heldChose;
    return '';
  };

  const paint = (): void => {
    const c = current();
    const pane = c && c.pane && hasPane(c.pane) ? c.pane : '';
    const there = pane !== '' && activePane() === pane;
    setAttr(toggle, 'aria-pressed', on ? 'true' : 'false');
    setAttr(toggle, 'title', on ? F.toggleOn(keyText(FOLLOW_KEY)) : F.toggleOff(keyText(FOLLOW_KEY)));
    setAttr(toggle, 'aria-label', on ? F.on : F.off);
    const line = c ? (c.waiting ? F.waiting(c.who, c.doing) : F.working(c.who, c.doing)) + (elsewhere(c) ? F.elsewhere(c.project) : '') : '';
    setText(what.querySelector('.text'), line);
    const stays = c !== null && pane !== '' && !there;
    const goes = stays ? (elsewhere(c) ? F.openIt(c.project, paneTitle(pane)) : F.goTo(paneTitle(pane))) : '';
    setAttr(what, 'title', c ? [held && stays ? held : '', goes].filter(Boolean).join(' ') || line : null);
    what.disabled = !stays;
    setAttr(root, 'data-state', !c ? 'idle' : stays ? 'held' : 'working');
    setAttr(root, 'data-waiting', c?.waiting ? '' : null);
    const mark = c && pane && !elsewhere(c) ? (c.ended === 0 ? F.here(c.who, c.doing) : F.was(c.who, c.doing)) : '';
    markAgent(pane, mark);
    if (there && mark) setText(note.querySelector('.text'), mark);
    setAttr(note, 'data-shown', there && mark ? '' : null);
    setAttr(note, 'data-active', c && c.ended === 0 ? '' : null);
    if (watchers.size) {
      const rows = activity();
      for (const cb of watchers) cb(rows);
    }
  };

  const plan = (): void => {
    window.clearTimeout(lingerTimer);
    let soonest = Infinity;
    for (const c of calls.values()) if (c.ended) soonest = Math.min(soonest, c.ended + LINGER_MS - now());
    if (soonest !== Infinity) lingerTimer = window.setTimeout(() => {
      paint();
      plan();
    }, Math.max(20, soonest + 20));
  };

  const visit = (pane: string): void => {
    moving = true;
    try {
      ctx.openPane(pane);
    } finally {
      moving = false;
    }
    movedAt = now();
    held = '';
  };

  const go = (c: Call): void => {
    visit(c.pane);
    announce(F.working(c.who, c.doing));
  };

  const attempt = (): void => {
    moveTimer = 0;
    const c = current();
    if (!c || !c.pane || !hasPane(c.pane)) return;
    if (activePane() === c.pane) {
      held = '';
      paint();
      return;
    }
    const why = reason(c);
    if (why) held = why;
    else go(c);
    paint();
  };

  const schedule = (): void => {
    const due = Math.max(now() + SETTLE_MS, movedAt + HOLD_MS);
    window.clearTimeout(moveTimer);
    moveTimer = window.setTimeout(attempt, due - now());
  };

  const trim = (): void => {
    if (calls.size <= KEPT) return;
    const old = [...calls.values()].filter((c) => c.ended).sort((a, b) => a.started - b.started);
    for (const c of old.slice(0, calls.size - KEPT)) calls.delete(c.id);
  };

  const began = (d: Fields, started: number): Call | null => {
    const id = text(d.id);
    if (!id) return null;
    const c: Call = {
      id,
      operation: text(d.operation),
      pane: text(d.pane),
      doing: text(d.doing) || text(d.title).toLowerCase(),
      who: text(d.who) || 'An agent',
      project: text(d.project),
      binds: d.bindsProject === true,
      started,
      ended: 0,
      waiting: '',
    };
    calls.set(id, c);
    trim();
    return c;
  };

  const onAgents = (ev: LiveEvent): void => {
    const d = (ev.data ?? {}) as Fields;
    if (ev.name === 'agents.call') {
      const c = began(d, now());
      if (c?.pane) schedule();
    } else if (ev.name === 'agents.done') {
      const c = calls.get(text(d.id));
      if (c) {
        c.ended = now();
        c.waiting = '';
        plan();
      }
    } else return;
    paint();
  };

  const onConsent = (ev: LiveEvent): void => {
    const d = (ev.data ?? {}) as { id?: unknown; operation?: unknown; project?: unknown };
    const id = text(d.id);
    if (ev.name === 'consent.asked') {
      let found: Call | null = null;
      for (const c of calls.values()) {
        if (c.ended || c.waiting || c.operation !== text(d.operation) || c.project !== text(d.project)) continue;
        if (!found || c.started > found.started) found = c;
      }
      if (found) found.waiting = id;
    } else if (ev.name === 'consent.answered') {
      for (const c of calls.values()) if (c.waiting === id) c.waiting = '';
    } else return;
    paint();
  };

  const backlog = async (): Promise<void> => {
    let got: { calls?: Fields[] };
    try {
      got = await engine.read<{ calls?: Fields[] }>('/api/mcp/calls');
    } catch {
      return;
    }
    const list = Array.isArray(got?.calls) ? got.calls : [];
    const done = new Set(list.filter((d) => d.type === 'done').map((d) => text(d.id)));
    const fresh = Date.now() / 1000 - BACKLOG_S;
    for (const d of list) {
      const id = text(d.id);
      if (d.type !== 'call' || done.has(id) || calls.has(id) || typeof d.at !== 'number' || d.at < fresh) continue;
      began(d, now() - (Date.now() / 1000 - d.at) * 1000);
    }
    paint();
  };

  const press = (): void => {
    const c = current();
    if (!c || !c.pane || !hasPane(c.pane)) return;
    if (!elsewhere(c)) {
      visit(c.pane);
      paint();
      return;
    }
    const p = ctx.projects.state().list.find((x) => x.id === c.project);
    if (!p) return;
    void ctx.projects.open(p.path).then(() => {
      visit(c.pane);
      paint();
    }, () => undefined);
  };

  const setOn = (next: boolean): void => {
    if (next === on) return;
    on = next;
    held = '';
    paint();
    announce(on ? F.on : F.off);
    void ctx.settings.set({ follow: next }).catch(() => {
      on = !next;
      paint();
    });
  };

  window.addEventListener('keydown', (ev) => {
    const at = ev.target instanceof Element ? ev.target : null;
    if (at?.closest(EDITABLE) || at?.closest(TERMINAL)) typed = now();
  }, true);
  onPaneChange(() => {
    if (!moving) chose = now();
    paint();
  });
  toggle.addEventListener('click', () => setOn(!on));
  what.addEventListener('click', press);
  ctx.settings.watch((st) => {
    if (!st.values || st.values.follow === on) return;
    on = st.values.follow;
    paint();
  });
  ctx.projects.watch(() => paint());
  ctx.live.on('agents', onAgents);
  ctx.live.on('consent', onConsent);
  ctx.live.on(ctx.live.opened, () => void backlog());
  paint();

  return {
    watch: (cb) => {
      watchers.add(cb);
      cb(activity());
      return () => watchers.delete(cb);
    },
    commands: () => [
      {
        id: 'agents.follow',
        group: 'agents',
        icon: 'follow',
        title: () => (on ? F.commandOff : F.commandOn),
        detail: () => F.commandDetail,
        keys: FOLLOW_KEY,
        run: () => setOn(!on),
      },
      {
        id: 'agents.followGo',
        group: 'agents',
        icon: 'arrow',
        title: () => F.commandGo,
        detail: () => F.commandGoDetail,
        blocked: () => {
          const c = current();
          return c && c.pane && hasPane(c.pane) ? '' : F.nobody;
        },
        run: press,
      },
    ],
  };
}
