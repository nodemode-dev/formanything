import { S } from './strings';

export const ENGINE_ORIGIN = 'http://127.0.0.1:8269';
const WINDOW_PORTS = new Set(['6269', '6270']);
const KEY_HEADER = 'X-Formanything-Window-Key';
const KEY_STORE = 'formanything.window-key';
const TIMEOUT_MS = 3000;
const UP_EVERY_MS = 10000;
const DOWN_EVERY_MS = 3000;

export type EngineState = 'wait' | 'up' | 'down';

export interface EngineStatus {
  state: EngineState;
  version: string;
  app: string;
  detail: string;
}

export interface Health {
  ok: boolean;
  app: string;
  version: string;
}

export class EngineError extends Error {
  status: number;
  code: string;
  field: string;
  constructor(status: number, message: string, code = '', field = '') {
    super(message);
    this.name = 'EngineError';
    this.status = status;
    this.code = code;
    this.field = field;
  }
}

function sameOrigin(): boolean {
  return location.protocol === 'http:' || location.protocol === 'https:';
}

function url(path: string): string {
  const p = path.startsWith('/api/') ? path : `/api/${path.replace(/^\/+/, '')}`;
  return sameOrigin() ? p : `${ENGINE_ORIGIN}${p}`;
}

export function engineAddress(): string {
  if (sameOrigin() && !WINDOW_PORTS.has(location.port)) return location.host;
  return new URL(ENGINE_ORIGIN).host;
}

let key = '';
let packaged = false;
let loading: Promise<void> | null = null;

function remembered(): string {
  try {
    return sessionStorage.getItem(KEY_STORE) ?? '';
  } catch {
    return '';
  }
}

function remember(value: string): void {
  try {
    sessionStorage.setItem(KEY_STORE, value);
  } catch {
    return;
  }
}

let held = false;
const heldListeners = new Set<(held: boolean) => void>();

function setHeld(next: boolean): void {
  if (next === held) return;
  held = next;
  for (const cb of heldListeners) cb(held);
}

export function watchHeld(cb: (held: boolean) => void): () => void {
  heldListeners.add(cb);
  cb(held);
  return () => heldListeners.delete(cb);
}

const CLAIM = /(?:^#|&)claim=([A-Za-z0-9_-]{16,128})(?:&|$)/;
let claimCode = '';

function takeClaimCode(): string {
  const found = CLAIM.exec(location.hash);
  if (found) {
    claimCode = found[1];
    history.replaceState(history.state, '', location.pathname + location.search);
  }
  return claimCode;
}

async function claim(): Promise<string> {
  const code = takeClaimCode();
  if (!code) return '';
  try {
    const res = await fetch(url('/api/window/key'), { method: 'POST', headers: { 'X-FormAnything-Claim': code }, signal: AbortSignal.timeout(TIMEOUT_MS) });
    const body = res.ok ? ((await res.json()) as { key?: unknown }) : {};
    if (res.status === 409) setHeld(true);
    else if (typeof body.key === 'string' && body.key) setHeld(false);
    return typeof body.key === 'string' ? body.key : '';
  } catch {
    return '';
  }
}

async function load(): Promise<void> {
  const holder = window as unknown as { __FORMANYTHING_WINDOW_KEY?: unknown };
  const given = holder.__FORMANYTHING_WINDOW_KEY;
  delete holder.__FORMANYTHING_WINDOW_KEY;
  if (typeof given === 'string' && given) {
    key = given;
    packaged = true;
    return;
  }
  key = remembered();
  if (key) return;
  key = await claim();
  if (key) remember(key);
}

export function loadWindowKey(): Promise<void> {
  loading ??= load();
  return loading;
}

async function keyHeaders(): Promise<Record<string, string>> {
  await loadWindowKey();
  if (!key && !packaged) {
    key = await claim();
    if (key) remember(key);
  }
  return key ? { [KEY_HEADER]: key } : {};
}

async function reclaim(): Promise<boolean> {
  if (packaged) return false;
  const claimed = await claim();
  if (!claimed || claimed === key) return false;
  key = claimed;
  remember(claimed);
  return true;
}

function errorOf(status: number, body: unknown, fallback: string): EngineError {
  const plain = fallback || S.engine.answered(status);
  if (!body || typeof body !== 'object') return new EngineError(status, plain);
  const b = body as Record<string, unknown>;
  const e = b.error;
  if (e && typeof e === 'object') {
    const r = e as Record<string, unknown>;
    const text = (v: unknown) => (typeof v === 'string' ? v : '');
    return new EngineError(status, text(r.message) || plain, text(r.code), text(r.field));
  }
  const d = b.detail ?? b.message;
  return new EngineError(status, typeof d === 'string' && d ? d : plain);
}

export async function windowHello(): Promise<string> {
  await keyHeaders();
  return JSON.stringify({ type: 'window', key });
}

export function socketUrl(path: string): string {
  const p = url(path);
  if (p.startsWith('http')) return p.replace(/^http/, 'ws');
  return `${location.protocol === 'https:' ? 'wss:' : 'ws:'}//${location.host}${p}`;
}

export async function request<T>(method: string, path: string, body?: unknown, timeoutMs = TIMEOUT_MS, keyed = false): Promise<T> {
  const write = keyed || (method !== 'GET' && method !== 'HEAD');
  const send = async (): Promise<Response> => {
    const headers: Record<string, string> = { accept: 'application/json' };
    if (body !== undefined) headers['content-type'] = 'application/json';
    if (write) Object.assign(headers, await keyHeaders());
    return fetch(url(path), {
      method,
      headers,
      body: body === undefined ? undefined : JSON.stringify(body),
      signal: AbortSignal.timeout(timeoutMs),
    });
  };
  let res: Response;
  try {
    res = await send();
    if (res.status === 403 && write && (await reclaim())) res = await send();
  } catch (err) {
    const late = err instanceof DOMException && err.name === 'TimeoutError';
    throw new EngineError(0, late ? S.engine.late : S.engine.unreachable, late ? 'timeout' : 'unreachable');
  }
  let text: string;
  try {
    text = await res.text();
  } catch (err) {
    const late = err instanceof DOMException && (err.name === 'TimeoutError' || err.name === 'AbortError');
    throw new EngineError(0, late ? S.engine.cutLate : S.engine.cut, late ? 'timeout' : 'unreachable');
  }
  let data: unknown = null;
  try {
    data = text ? JSON.parse(text) : null;
  } catch {
    data = null;
  }
  if (!res.ok) throw errorOf(res.status, data, res.statusText);
  return data as T;
}

export const engine = {
  get: <T>(path: string, timeoutMs?: number) => request<T>('GET', path, undefined, timeoutMs),
  post: <T>(path: string, body?: unknown, timeoutMs?: number) => request<T>('POST', path, body, timeoutMs),
  put: <T>(path: string, body?: unknown, timeoutMs?: number) => request<T>('PUT', path, body, timeoutMs),
  del: <T>(path: string) => request<T>('DELETE', path),
  read: <T>(path: string, timeoutMs?: number) => request<T>('GET', path, undefined, timeoutMs, true),
};

function readHealth(raw: unknown): Health | null {
  if (!raw || typeof raw !== 'object') return null;
  const h = raw as Record<string, unknown>;
  if (h.ok !== true || typeof h.app !== 'string' || typeof h.version !== 'string') return null;
  return { ok: true, app: h.app, version: h.version };
}

let status: EngineStatus = { state: 'wait', version: '', app: '', detail: '' };
const listeners = new Set<(s: EngineStatus) => void>();
let timer = 0;
let checking: Promise<EngineStatus> | null = null;

function publish(next: EngineStatus): void {
  if (next.state === status.state && next.version === status.version && next.app === status.app && next.detail === status.detail) return;
  status = next;
  for (const cb of listeners) cb(status);
}

async function probe(): Promise<EngineStatus> {
  try {
    const h = readHealth(await engine.get<unknown>('/api/health'));
    if (!h) return { state: 'down', version: '', app: '', detail: S.engine.garbled };
    if (h.app !== 'formanything') return { state: 'down', version: h.version, app: h.app, detail: S.engine.another(h.app) };
    return { state: 'up', version: h.version, app: h.app, detail: '' };
  } catch (err) {
    const answered = err instanceof EngineError && err.status > 0 && err.status < 500;
    const detail = answered ? (err as EngineError).message : S.engine.nothing;
    return { state: 'down', version: '', app: '', detail };
  }
}

export function checkEngine(): Promise<EngineStatus> {
  checking ??= probe().then((next) => {
    checking = null;
    publish(next);
    window.clearTimeout(timer);
    timer = window.setTimeout(() => void checkEngine(), next.state === 'up' ? UP_EVERY_MS : DOWN_EVERY_MS);
    return next;
  });
  return checking;
}

export function engineStatus(): EngineStatus {
  return status;
}

export function watchEngine(cb: (s: EngineStatus) => void): () => void {
  listeners.add(cb);
  cb(status);
  return () => listeners.delete(cb);
}

export function startEngineWatch(): void {
  window.addEventListener('focus', () => void checkEngine());
  window.addEventListener('online', () => void checkEngine());
  window.addEventListener('form-resume', () => void checkEngine());
  void checkEngine();
}
