import { engine } from '../engine';
import { live } from './live';
import { S } from '../strings';

export interface Finding {
  clause: string;
  level: 'MUST' | 'SHOULD';
  rule: string;
  message: string;
  file: string | null;
  line: number | null;
}

export interface ReviewItem {
  clause: string;
  rule: string;
}

export interface ContractReport {
  format: 'form-app-contract-report';
  format_version: 1;
  contract: number;
  folder: string;
  app: string | null;
  version: string | null;
  ok: boolean;
  counts: { checked: number; must_failed: number; should_failed: number; review: number };
  problems: Finding[];
  review: ReviewItem[];
  marked?: Marked[];
  explain?: Record<string, Explained>;
}

export interface Explained {
  text: string;
  looked_at: string;
  change: string;
}

export interface Marked {
  clause: string;
  message: string;
  file: string | null;
  line: number | null;
}

export type CheckState = 'idle' | 'running' | 'done' | 'error';

export interface CheckRun {
  id: string;
  state: CheckState;
  report: ContractReport | null;
  error: string;
  at: number;
}

const CHECK_WAIT_MS = 120000;
const runs = new Map<string, CheckRun>();
const listeners = new Set<(run: CheckRun) => void>();

function idle(id: string): CheckRun {
  return { id, state: 'idle', report: null, error: '', at: 0 };
}

function publish(run: CheckRun): void {
  runs.set(run.id, run);
  for (const cb of listeners) cb(run);
}

function readReport(raw: unknown): ContractReport {
  const r = raw as Partial<ContractReport> | null;
  if (!r || r.format !== 'form-app-contract-report' || !Array.isArray(r.problems) || !Array.isArray(r.review) || !r.counts) {
    throw new Error(S.check.badReport);
  }
  return r as ContractReport;
}

const mine = new Set<string>();

async function reread(id: string): Promise<void> {
  if (mine.has(id)) return;
  try {
    const raw = await engine.get<{ checked_at?: string | null; report?: unknown }>(`/api/projects/${encodeURIComponent(id)}/check`);
    if (mine.has(id) || !raw?.report) throw new Error(S.check.badReport);
    const at = Date.parse(raw.checked_at ?? '');
    publish({ id, state: 'done', report: readReport(raw.report), error: '', at: Number.isNaN(at) ? Date.now() : at });
  } catch {
    const was = runs.get(id);
    if (was?.state === 'running' && !mine.has(id)) publish({ ...was, state: was.report ? 'done' : 'idle' });
  }
}

let watching = false;

function start(): void {
  if (watching) return;
  watching = true;
  live.on('project.checked', (ev) => {
    const id = (ev.data as { id?: unknown } | null)?.id;
    if (typeof id === 'string') void reread(id);
  });
  live.on(live.opened, () => {
    for (const was of runs.values()) if (was.state !== 'idle') void reread(was.id);
  });
  live.on('agents', (ev) => {
    const d = ev.data as { operation?: unknown; project?: unknown; ok?: unknown } | null;
    if (d?.operation !== 'check' || typeof d.project !== 'string' || !d.project || mine.has(d.project)) return;
    const was = runs.get(d.project) ?? idle(d.project);
    if (ev.name === 'agents.call' && was.state !== 'running') publish({ ...was, state: 'running', error: '' });
    if (ev.name === 'agents.done' && d.ok !== true && was.state === 'running') void reread(d.project);
  });
}

async function run(id: string): Promise<CheckRun> {
  const before = runs.get(id) ?? idle(id);
  if (before.state === 'running') return before;
  mine.add(id);
  publish({ ...before, state: 'running', error: '' });
  try {
    const raw = await engine.post<unknown>(`/api/projects/${encodeURIComponent(id)}/check`, undefined, CHECK_WAIT_MS);
    const done: CheckRun = { id, state: 'done', report: readReport(raw), error: '', at: Date.now() };
    publish(done);
    return done;
  } catch (err) {
    const failed: CheckRun = { ...before, state: 'error', error: err instanceof Error ? err.message : String(err) };
    publish(failed);
    return failed;
  } finally {
    mine.delete(id);
  }
}

function last(id: string): CheckRun {
  return runs.get(id) ?? idle(id);
}

function watch(cb: (run: CheckRun) => void): () => void {
  listeners.add(cb);
  return () => listeners.delete(cb);
}

async function load(id: string): Promise<CheckRun> {
  if (runs.has(id)) return last(id);
  try {
    const raw = await engine.get<{ checked_at?: string | null; report?: unknown }>(`/api/projects/${encodeURIComponent(id)}/check`);
    if (runs.has(id) || !raw?.report) return last(id);
    const at = Date.parse(raw.checked_at ?? '');
    const kept: CheckRun = { id, state: 'done', report: readReport(raw.report), error: '', at: Number.isNaN(at) ? 0 : at };
    publish(kept);
    return kept;
  } catch {
    return last(id);
  }
}

export const checks = { run, last, watch, load, start };
export type ChecksApi = typeof checks;
