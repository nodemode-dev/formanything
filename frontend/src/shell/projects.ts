import { engine, watchEngine } from '../engine';
import { storage } from './storage';
import { live } from './live';
import { S } from '../strings';

export interface Project {
  id: string;
  name: string;
  path: string;
  version: string | null;
  licence: string | null;
  kind: string | null;
  opened_at: string | number | null;
  exists: boolean;
}

export interface NewProject {
  name: string;
  id: string;
  folder: string;
  stack?: string;
  identifier?: string;
  kind?: string;
  summary?: string;
  licence?: string;
  hue?: string;
  window_port?: number;
  engine_port?: number;
}

export type ListState = 'loading' | 'ready' | 'error';

export interface ProjectsState {
  list: Project[];
  state: ListState;
  error: string;
  currentId: string;
}

const CURRENT = 'formanything.project';
const MAKE_WAIT_MS = 60000;

let st: ProjectsState = { list: [], state: 'loading', error: '', currentId: storage.get(CURRENT) ?? '' };
let signature = '';
const listeners = new Set<(s: ProjectsState) => void>();
let loading: Promise<void> | null = null;

function publish(next: ProjectsState): void {
  const sig = JSON.stringify(next);
  if (sig === signature) return;
  signature = sig;
  st = next;
  for (const cb of listeners) cb(st);
}

function readList(raw: unknown): Project[] {
  const list = raw && typeof raw === 'object' ? (raw as { projects?: unknown }).projects : null;
  return Array.isArray(list) ? (list.filter((p) => p && typeof p === 'object' && typeof p.id === 'string') as Project[]) : [];
}

function readProject(raw: unknown): Project {
  const p = raw && typeof raw === 'object' ? (raw as { project?: unknown }).project : null;
  if (!p || typeof p !== 'object' || typeof (p as Project).id !== 'string') throw new Error(S.common.noProject);
  return p as Project;
}

function setCurrent(id: string): void {
  storage.set(CURRENT, id);
  publish({ ...st, currentId: id });
}

function refresh(): Promise<void> {
  loading ??= engine
    .get<unknown>('/api/projects')
    .then((raw) => publish({ ...st, list: readList(raw), state: 'ready', error: '' }))
    .catch((err: unknown) => {
      const error = err instanceof Error ? err.message : String(err);
      publish({ ...st, state: st.state === 'ready' ? 'ready' : 'error', error });
    })
    .finally(() => {
      loading = null;
    });
  return loading;
}

async function open(path: string): Promise<Project> {
  const project = readProject(await engine.post<unknown>('/api/projects/open', { path }));
  setCurrent(project.id);
  await refresh();
  return project;
}

const madeNotes = new Map<string, string[]>();

function notes(id: string): string[] {
  return madeNotes.get(id) ?? [];
}

async function create(body: NewProject): Promise<Project> {
  const raw = await engine.post<unknown>('/api/projects/new', body, MAKE_WAIT_MS);
  const project = readProject(raw);
  const r = raw as { note?: unknown; kit_notes?: unknown };
  const kit = Array.isArray(r.kit_notes) ? r.kit_notes : [];
  madeNotes.set(project.id, [r.note, ...kit].filter((n): n is string => typeof n === 'string' && n.trim() !== ''));
  setCurrent(project.id);
  await refresh();
  return project;
}

async function forget(id: string): Promise<void> {
  await engine.del<unknown>(`/api/projects/${encodeURIComponent(id)}`);
  if (st.currentId === id) setCurrent('');
  await refresh();
}

function close(): void {
  if (st.currentId) setCurrent('');
}

function current(): Project | null {
  return st.list.find((p) => p.id === st.currentId) ?? null;
}

function watch(cb: (s: ProjectsState) => void): () => void {
  listeners.add(cb);
  cb(st);
  return () => listeners.delete(cb);
}

let started = false;

function start(): void {
  if (started) return;
  started = true;
  let was = '';
  watchEngine((s) => {
    if (s.state === 'up' && was !== 'up') void refresh();
    if (s.state === 'down' && st.state === 'loading') publish({ ...st, state: 'error', error: S.engine.unreachable });
    was = s.state;
  });
  live.on('projects', () => void refresh());
  live.on(live.opened, () => void refresh());
}

export const projects = { refresh, open, create, forget, close, current, watch, start, notes, state: () => st };
export type ProjectsApi = typeof projects;
