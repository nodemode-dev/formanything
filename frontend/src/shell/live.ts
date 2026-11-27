import { socketUrl, windowHello } from '../engine';

export interface LiveEvent {
  name: string;
  data: unknown;
}

type Listener = (event: LiveEvent) => void;

const FIRST_WAIT_MS = 1000;
const LONGEST_WAIT_MS = 15000;
const OPENED = 'live.open';

const listeners = new Map<string, Set<Listener>>();
let socket: WebSocket | null = null;
let wait = FIRST_WAIT_MS;
let started = false;

function tell(event: LiveEvent): void {
  for (const [prefix, set] of listeners) {
    if (event.name !== prefix && !event.name.startsWith(`${prefix}.`)) continue;
    for (const cb of set) {
      try {
        cb(event);
      } catch (err) {
        console.error(err);
      }
    }
  }
}

function read(raw: unknown): LiveEvent | null {
  if (typeof raw !== 'string') return null;
  try {
    const v = JSON.parse(raw) as { name?: unknown; data?: unknown };
    return typeof v.name === 'string' ? { name: v.name, data: v.data ?? null } : null;
  } catch {
    return null;
  }
}

function later(): void {
  window.setTimeout(connect, wait);
  wait = Math.min(wait * 2, LONGEST_WAIT_MS);
}

function connect(): void {
  let made: WebSocket;
  try {
    made = new WebSocket(socketUrl('/api/live'));
  } catch {
    later();
    return;
  }
  socket = made;
  made.addEventListener('open', () => {
    void windowHello().then((hello) => {
      if (made.readyState === WebSocket.OPEN) made.send(hello);
    });
  });
  made.addEventListener('message', (msg) => {
    const event = read(msg.data);
    if (!event) return;
    if (event.name === 'hello') {
      wait = FIRST_WAIT_MS;
      tell({ name: OPENED, data: null });
      return;
    }
    tell(event);
  });
  made.addEventListener('close', () => {
    if (socket === made) socket = null;
    later();
  });
}

export const live = {
  start(): void {
    if (started) return;
    started = true;
    connect();
  },
  on(prefix: string, cb: Listener): () => void {
    let set = listeners.get(prefix);
    if (!set) {
      set = new Set();
      listeners.set(prefix, set);
    }
    set.add(cb);
    return () => set.delete(cb);
  },
  opened: OPENED,
};

export type LiveApi = typeof live;
