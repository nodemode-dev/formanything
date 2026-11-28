import type { ChatMode, ConsentRequest, DockAdapter, DockAgentStatus, DockChannel, DockChatEvent, DockChatStatus, DockErrorKind, DockKind, DockOpen, DockProgramStatus, DockTerminal, PtyKind } from './dock/adapter';
import { Dock } from './dock/dock';
import './dock/dock.css';
import './styles/dock-tokens.css';
import { engine, EngineError, socketUrl, watchHeld, windowHello } from './engine';
import type { ShellContext } from './shell';
import { S } from './strings';
import { passes } from './shell/keys';
import { DOCK_CHORD, keyText, matches } from './shell/commands';

type Extra = 'antigravity';
type Kind = Exclude<PtyKind, 'agent'> | Extra;
type Program = 'claude' | 'codex' | 'cursor' | Extra;

interface Row { id: string; title: string; alive?: boolean; kind?: string; tip?: string; code?: number | null; signal?: number | null }
interface Ended { type?: string; code?: number | null; signal?: number | null }
interface Listing { terminals: Row[]; contract?: string; pty?: boolean }
interface ProgramRow { installed?: boolean; version?: string | null; install?: string; signedIn?: boolean | null; label?: string; note?: string }
interface Status { contract?: string; programs?: Partial<Record<Program, ProgramRow>> }
interface Ask { id: string; agent?: string; tool?: string; operation?: string; title?: string; target?: string; summary?: string; project?: string; expires?: number }
interface Pending { windows?: number; pending?: Ask[] }
interface ChatStatus extends ProgramRow { running: boolean; state: string; session: string | null; mode?: ChatMode; folder?: string | null; formmcp?: boolean }

export const DOCK_KEY = 'formanything.dock';
export const DOCK_SIZES = { minHeight: 140, maxHeightShare: 0.7, defaultHeight: 300, minWidth: 320, maxWidthShare: 0.6, defaultWidth: 560 };
export const DOCK_RIGHT_MIN = 960;
const CONTRACT_MAJOR = '2.';
const KINDS: Kind[] = ['shell', 'claude', 'codex', 'cursor', 'antigravity'];
const PROGRAMS: Program[] = ['claude', 'codex', 'cursor', 'antigravity'];
const ALL_TABS: Array<DockKind | Extra> = ['chat', 'shell', 'claude', 'codex', 'cursor', 'antigravity'];
const REFUSED = new Set(['window_key', 'origin', 'refused']);
export const dockChord = (): string => keyText(DOCK_CHORD);

export type AgentProgram = Program;
export type DockRow = Row;
export type DockOpener = (kind: string, o: DockOpen) => Promise<DockRow>;
const PASTE_ENTER_MS = 250;
let nextOpener: DockOpener | null = null;
let nextPrompt = '';

export function openNext(open: DockOpener): void {
  nextOpener = open;
}

function request(r: Ask): ConsentRequest {
  const title = r.title || r.tool || r.operation || '';
  const what = title ? S.dock.askedTool(title, r.project ?? '', r.target ?? '') : S.dock.asked;
  const notes = [r.summary, S.dock.onceNote].filter((n): n is string => typeof n === 'string' && n.length > 0);
  return {
    id: r.id,
    agent: r.agent ?? '',
    what,
    offers: ['deny', 'once'],
    always: 'agent',
    escape: 'deny',
    notes,
    ...(typeof r.expires === 'number' ? { expires: r.expires < 1e12 ? r.expires * 1000 : r.expires } : {}),
  };
}

const kindOf = (value: string | undefined): Kind | 'agent' => (value === 'agent' ? 'agent' : KINDS.includes(value as Kind) ? (value as Kind) : 'shell');

function program(row: ProgramRow | undefined): DockProgramStatus | undefined {
  if (!row) return undefined;
  return {
    installed: row.installed === true,
    version: row.version ?? null,
    install: row.install ?? '',
    signedIn: row.signedIn ?? null,
    ...(row.label ? { label: row.label } : {}),
    ...(row.note ? { note: row.note } : {}),
  };
}

function errorKind(err: unknown): DockErrorKind | null {
  if (err instanceof TypeError) return 'unreachable';
  if (!(err instanceof EngineError)) return null;
  if (err.status === 0 || err.status === 502 || err.status === 503 || err.status === 504) return 'unreachable';
  if (err.code === 'not_installed') return 'notInstalled';
  if (err.code === 'busy' || err.status === 429) return 'busy';
  if (REFUSED.has(err.code) || err.status === 403) return 'refused';
  if (err.code === 'old_engine' || ((err.status === 404 || err.status === 405) && !err.code)) return 'oldEngine';
  return null;
}

export function isChord(event: KeyboardEvent): boolean {
  return matches(DOCK_CHORD, event);
}

function stale(contract: string | undefined): void {
  if (!contract || !contract.startsWith(CONTRACT_MAJOR)) throw new EngineError(404, S.dock.oldEngine, 'old_engine');
}

export interface WindowDock {
  dock: Dock<Extra>;
  terminals(): number;
  prime(): void;
  program(kind: AgentProgram, text?: string): Promise<boolean>;
}

export function windowDock(ctx: ShellContext): WindowDock {
  const open = new Map<string, Kind | 'agent'>();
  const living = new Set<string>();
  const senders = new Map<string, (chunk: string) => void>();
  let pty = true;
  let held = false;
  let refresh = (): void => undefined;
  const project = (): string | undefined => ctx.projects.current()?.id || undefined;

  const record = (row: Row): DockTerminal<Extra> => {
    const kind = kindOf(row.kind);
    open.set(row.id, kind);
    if (row.alive === false) living.delete(row.id);
    else living.add(row.id);
    const status = row.alive === false ? S.dock.ended(row.code ?? null, row.signal ?? null) : '';
    return { id: row.id, title: row.title, alive: row.alive !== false, kind, ...(row.tip ? { tip: row.tip } : {}), ...(status ? { status } : {}) };
  };

  const channel = async (id: string): Promise<DockChannel> => {
    const hello = await windowHello();
    let data = (_chunk: string | Uint8Array): void => undefined;
    let exit = (): void => undefined;
    let lost = (): void => undefined;
    let size: { cols: number; rows: number } | null = null;
    const socket = new WebSocket(socketUrl(`/api/terminal/${encodeURIComponent(id)}/stream`));
    socket.binaryType = 'arraybuffer';
    const send = (message: unknown): void => {
      if (socket.readyState === WebSocket.OPEN) socket.send(JSON.stringify(message));
    };
    socket.addEventListener('open', () => {
      socket.send(hello);
      if (size) send({ type: 'resize', ...size });
    });
    let status = (_text: string): void => undefined;
    let ended = false;
    socket.addEventListener('message', (msg) => {
      if (typeof msg.data === 'string') {
        if (ended && msg.data) {
          ended = false;
          status('');
        }
        data(msg.data);
        return;
      }
      let ctl: Ended;
      try {
        ctl = JSON.parse(new TextDecoder().decode(msg.data as ArrayBuffer)) as Ended;
      } catch {
        return;
      }
      if (ctl.type !== 'exit') return;
      living.delete(id);
      data(`\r\n\x1b[2m${S.dock.exited(S.dock.names[open.get(id) ?? 'shell'] ?? '')}\x1b[0m\r\n`);
      ended = true;
      status(S.dock.ended(ctl.code ?? null, ctl.signal ?? null));
      exit();
    });
    const typeIn = (chunk: string): void => send({ type: 'input', data: chunk });
    senders.set(id, typeIn);
    socket.addEventListener('close', () => {
      if (senders.get(id) === typeIn) senders.delete(id);
      lost();
    });
    return {
      send: (chunk) => send({ type: 'input', data: chunk }),
      resize: (cols, rows) => {
        size = { cols, rows };
        send({ type: 'resize', cols, rows });
      },
      onData: (handler) => {
        data = handler;
      },
      onExit: (handler) => {
        exit = handler;
      },
      onClose: (handler) => {
        lost = handler;
      },
      onStatus: (handler) => {
        status = handler;
      },
      close: () => socket.close(),
    };
  };

  const chatLead = (s: ChatStatus): string => S.dock.chatLead(s.folder ?? null, s.formmcp === true);
  let chatRead: Promise<unknown> = Promise.resolve();
  const readChat = async (): Promise<DockChatStatus | null> => {
    const id = project();
    try {
      const s = await engine.read<ChatStatus>(`/api/chat/status${id ? `?project=${encodeURIComponent(id)}` : ''}`, 30000);
      return {
        installed: s.installed === true,
        version: s.version ?? null,
        signedIn: s.signedIn ?? null,
        install: s.install ?? '',
        running: s.running,
        state: s.state,
        session: s.session ?? null,
        ...(s.mode ? { mode: s.mode } : {}),
        lead: chatLead(s),
      };
    } catch {
      return null;
    }
  };

  const adapter: DockAdapter<Extra> = {
    words: { app: S.dock.app, noun: S.dock.noun, example: S.dock.example, start: S.dock.start, lead: S.dock.lead },
    strings: {
      chatAbout: S.dock.chatAbout,
      askPlaceholder: S.dock.askPlaceholder,
      chatPlaceholder: S.dock.chatPlaceholder,
      tourAskBody: S.dock.tourAskBody,
    },
    placement: { mode: 'own', storage: { key: DOCK_KEY }, sizes: DOCK_SIZES, canDockRight: () => window.innerWidth >= DOCK_RIGHT_MIN },
    isDockChord: isChord,
    passKey: passes,
    chordLabel: dockChord,
    tabs: () => ({ builtin: pty ? ALL_TABS : ['chat'] }),
    classes: { iconButton: 'fa-dock-ibtn', button: 'btn', primaryButton: 'primary', input: 'input', select: 'fa-dock-select', note: 'fa-dock-note' },
    t: (_key, english) => english,
    onTheme: () => undefined,
    errors: {
      message: (err) => (held && errorKind(err) === 'refused' ? S.shell.heldElsewhere : err instanceof EngineError ? err.message : null),
      kind: errorKind,
    },
    firstRun: () => true,
    terminal: {
      list: async () => {
        const listed = await engine.read<Listing>('/api/terminal');
        stale(listed.contract);
        const can = listed.pty !== false;
        if (can !== pty) {
          pty = can;
          refresh();
        }
        open.clear();
        return listed.terminals.map(record);
      },
      open: async (kind, o) => {
        const own = nextOpener;
        nextOpener = null;
        const wanted = nextPrompt;
        nextPrompt = '';
        const prompt = o.prompt || wanted || undefined;
        if (own) return record(await own(kind, { ...o, ...(prompt ? { prompt } : {}) }));
        const body = { cols: o.cols, rows: o.rows, project: project() };
        if (kind === 'shell') return record(await engine.post<Row>('/api/terminal', body));
        if (kind === 'claude') return record(await engine.post<Row>('/api/claude/tab', { ...body, prompt, resume: o.resume || undefined }));
        return record(await engine.post<Row>('/api/agents/tab', { ...body, kind, ...(prompt ? { prompt } : {}) }));
      },
      restart: async (id) => {
        await engine.post(`/api/terminal/${encodeURIComponent(id)}/restart`);
      },
      close: async (id) => {
        open.delete(id);
        living.delete(id);
        await engine.del(`/api/terminal/${encodeURIComponent(id)}`);
      },
      channel,
      scrollback: 5000,
    },
    agentStatus: async (): Promise<DockAgentStatus<Extra> | null> => {
      let got: Status;
      try {
        got = await engine.read<Status>('/api/agents/status', 30000);
      } catch (err) {
        return errorKind(err) === 'refused' ? {} : null;
      }
      const out: DockAgentStatus<Extra> = {};
      for (const name of PROGRAMS) {
        const row = program(got.programs?.[name]);
        if (row) out[name] = row;
      }
      return out;
    },
    chat: {
      modes: ['ask', 'auto-edits', 'plan'],
      status: (): Promise<DockChatStatus | null> => {
        const asked = readChat();
        chatRead = asked;
        return asked;
      },
      send: async (text) => {
        await engine.post('/api/chat/send', { text });
      },
      start: async (mode, fresh) => {
        await engine.post('/api/chat/start', { mode: mode ?? 'ask', fresh, project: project() }, 30000);
      },
      stop: async () => {
        await engine.post('/api/chat/stop', undefined, 10000);
      },
      answer: async (id, allow) => {
        await engine.post('/api/chat/permission', { id, allow });
      },
      subscribe: (handlers) => {
        let socket: WebSocket | null = null;
        let off = false;
        let queue: Promise<unknown> = Promise.resolve();
        void windowHello().then((hello) => {
          if (off) return;
          const made = new WebSocket(socketUrl('/api/chat/stream'));
          socket = made;
          made.addEventListener('open', () => {
            made.send(hello);
            handlers.open();
          });
          made.addEventListener('message', (msg) => {
            let event: DockChatEvent;
            try {
              event = JSON.parse(String(msg.data)) as DockChatEvent;
            } catch {
              return;
            }
            queue = queue.then(() => chatRead).then(() => {
              if (!off) handlers.event(event);
            });
          });
          made.addEventListener('close', () => {
            if (!off) handlers.close();
          });
        });
        return () => {
          off = true;
          socket?.close();
        };
      },
    },
    consent: {
      subscribe: (add, withdraw) => {
        const shown = new Set<string>();
        let reading = false;
        let again = false;
        const read = async (): Promise<void> => {
          if (reading) {
            again = true;
            return;
          }
          reading = true;
          try {
            const got = await engine.read<Pending>('/api/consent/pending');
            const asks = Array.isArray(got?.pending) ? got.pending : [];
            const live = new Set(asks.map((r) => r.id));
            for (const id of [...shown]) {
              if (live.has(id)) continue;
              shown.delete(id);
              withdraw(id);
            }
            for (const r of asks) {
              if (typeof r.id !== 'string' || shown.has(r.id)) continue;
              shown.add(r.id);
              add(request(r));
            }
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
          if (event.name === 'consent.answered' && typeof d?.id === 'string') {
            if (shown.delete(d.id)) withdraw(d.id);
            return;
          }
          if (event.name === 'consent.asked') void read();
        });
      },
      answer: async (id, choice) => {
        await engine.post('/api/consent/answer', { id, answer: choice === 'deny' ? 'deny' : 'allow' });
      },
    },
  };

  const dock = new Dock<Extra>(adapter);
  refresh = () => dock.refresh();
  watchHeld((now) => {
    if (now === held) return;
    held = now;
    refresh();
  });
  ctx.live.on('agents', () => {
    if (![...open.values()].includes('agent')) void dock.sync();
  });
  let primed = false;
  const prime = (): void => {
    if (primed || !dock.isOpen()) return;
    primed = true;
    void engine.read<Status>('/api/agents/status', 30000).then(() => refresh(), () => { primed = false; });
  };
  const startProgram = async (kind: AgentProgram, text = ''): Promise<boolean> => {
    const tab = nextOpener ? undefined : [...open].find(([id, k]) => k === kind && living.has(id) && senders.has(id))?.[0];
    if (tab && text) {
      await dock.show(kind);
      const typeIn = senders.get(tab);
      if (!typeIn) return false;
      typeIn(`\x1b[200~${text}\x1b[201~`);
      window.setTimeout(() => senders.get(tab)?.('\r'), PASTE_ENTER_MS);
      return true;
    }
    if (tab) {
      await dock.show(kind);
      return true;
    }
    if (kind === 'claude') return dock.claude(text || undefined);
    nextPrompt = text;
    const made = await dock.program(kind);
    nextPrompt = '';
    return made;
  };
  return { dock, terminals: () => open.size, prime, program: startProgram };
}
