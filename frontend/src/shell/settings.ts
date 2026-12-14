import { engine, watchEngine } from '../engine';
import { live } from './live';
import { S } from '../strings';

export interface Settings {
  theme: string;
  accent: string;
  licence: string;
  home: string;
  licence_note: string | null;
  follow: boolean;
}

export interface SettingsState {
  values: Settings | null;
  error: string;
}

type Listener = (st: SettingsState) => void;

const listeners = new Set<Listener>();
let st: SettingsState = { values: null, error: '' };
let started = false;
let asking: Promise<void> | null = null;

function publish(next: SettingsState): void {
  st = next;
  for (const cb of listeners) cb(st);
}

function read(raw: unknown): Settings | null {
  if (!raw || typeof raw !== 'object') return null;
  const r = raw as Record<string, unknown>;
  if (typeof r.theme !== 'string' || typeof r.licence !== 'string') return null;
  return { theme: r.theme, accent: typeof r.accent === 'string' ? r.accent : 'spectrum', licence: r.licence, home: typeof r.home === 'string' ? r.home : '', licence_note: typeof r.licence_note === 'string' ? r.licence_note : null, follow: r.follow !== false };
}

function same(a: Settings | null, b: Settings | null): boolean {
  return !!a && !!b && a.theme === b.theme && a.accent === b.accent && a.licence === b.licence && a.home === b.home && a.licence_note === b.licence_note && a.follow === b.follow;
}

function take(raw: unknown): void {
  const values = read(raw);
  if (!values) return;
  if (same(values, st.values) && !st.error) return;
  publish({ values, error: '' });
}

function load(): Promise<void> {
  asking ??= engine
    .get<unknown>('/api/settings')
    .then(take)
    .catch((err: unknown) => publish({ ...st, error: err instanceof Error ? err.message : String(err) }))
    .finally(() => {
      asking = null;
    });
  return asking;
}

async function set(patch: Partial<Pick<Settings, 'theme' | 'accent' | 'licence' | 'follow'>>): Promise<Settings> {
  const raw = await engine.put<unknown>('/api/settings', patch);
  take(raw);
  const values = read(raw);
  if (!values) throw new Error(S.engine.garbled);
  return values;
}

function watch(cb: Listener): () => void {
  listeners.add(cb);
  cb(st);
  return () => listeners.delete(cb);
}

function start(): void {
  if (started) return;
  started = true;
  watchEngine((s) => {
    if (s.state === 'up' && !st.values) void load();
  });
  live.on('settings', () => void load());
  live.on(live.opened, () => void load());
}

export const settings = { start, load, set, watch, state: () => st };
export type SettingsApi = typeof settings;
