import { socketUrl, windowHello } from '../engine';

export interface LiveEvent {
  name: string;
  data: unknown;
}

type Listener = (event: LiveEvent) => void;

const FIRST_WAIT_MS = 1000;
const LONGEST_WAIT_MS = 15000;
const LOOK_MS = 5000;
const QUIET_MS = 17000;
const PONG_MS = 3000;
const LATE_MS = 1000;
const OPEN_MS = 6000;
const OPENED = 'live.open';

const listeners = new Map<string, Set<Listener>>();
let socket: WebSocket | null = null;
let heard = 0;
let retry: number | undefined;
let opening: number | undefined;
let probe: number | undefined;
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

function forget(): void {
  window.clearTimeout(retry);
  window.clearTimeout(opening);
  window.clearTimeout(probe);
  retry = opening = probe = undefined;
  const old = socket;
  socket = null;
  old?.close();
}

function later(): void {
  forget();
  retry = window.setTimeout(connect, wait);
  wait = Math.min(wait * 2, LONGEST_WAIT_MS);
}

function connect(): void {
  forget();
  let made: WebSocket;
  try {
    made = new WebSocket(socketUrl('/api/live'));
  } catch {
    later();
    return;
  }
  socket = made;
  heard = performance.now();
  opening = window.setTimeout(later, OPEN_MS);
  made.addEventListener('open', () => {
    void windowHello().then((hello) => {
      if (made.readyState === WebSocket.OPEN) made.send(hello);
    });
  });
  made.addEventListener('message', (msg) => {
    if (socket !== made) return;
    const event = read(msg.data);
    if (!event) return;
    heard = performance.now();
    if (event.name === 'hello') {
      window.clearTimeout(opening);
      opening = undefined;
      wait = FIRST_WAIT_MS;
      tell({ name: OPENED, data: null });
      return;
    }
    if (event.name === 'pong') {
      window.clearTimeout(probe);
      probe = undefined;
      return;
    }
    tell(event);
  });
  made.addEventListener('close', () => {
    if (socket === made) later();
  });
}

function ping(): void {
  if (socket?.readyState !== WebSocket.OPEN) {
    connect();
    return;
  }
  const sent = performance.now();
  socket.send('ping');
  probe = window.setTimeout(() => {
    probe = undefined;
    if (performance.now() - sent > PONG_MS + LATE_MS) ping();
    else connect();
  }, PONG_MS);
}

function check(): void {
  if (document.visibilityState !== 'visible' || probe !== undefined || opening !== undefined) return;
  ping();
}

function watchReturn(): void {
  for (const name of ['visibilitychange', 'resume']) document.addEventListener(name, check);
  for (const name of ['pageshow', 'focus', 'online', 'form-resume']) window.addEventListener(name, check);
  window.setInterval(() => {
    if (socket && performance.now() - heard > QUIET_MS) check();
  }, LOOK_MS);
}

export const live = {
  start(): void {
    if (started) return;
    started = true;
    watchReturn();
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
