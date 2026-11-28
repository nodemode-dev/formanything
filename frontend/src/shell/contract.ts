export type Level = 'MUST' | 'SHOULD';

export interface Clause {
  number: string;
  section: number;
  level: Level;
  tool: boolean;
  review: boolean;
  text: string;
}

export interface Section {
  number: number;
  title: string;
  clauses: Clause[];
}

export const CONTRACT: Section[] = [];

const listeners = new Set<() => void>();
let loading: Promise<void> | null = null;
let failures = 0;
let again = 0;
const RETRY_MS = 2000;
const RETRY_MAX_MS = 30000;
export const CONTRACT_WAIT_MS = 20000;

function readClause(raw: unknown): Clause | null {
  if (!raw || typeof raw !== 'object') return null;
  const c = raw as Record<string, unknown>;
  if (typeof c.number !== 'string' || (c.level !== 'MUST' && c.level !== 'SHOULD') || typeof c.text !== 'string') return null;
  return { number: c.number, section: Number(c.section) || sectionOf(c.number), level: c.level, tool: c.tool === true, review: c.review === true, text: c.text };
}

function readContract(raw: unknown): Section[] | null {
  const list = raw && typeof raw === 'object' ? (raw as { sections?: unknown }).sections : null;
  if (!Array.isArray(list)) return null;
  const out: Section[] = [];
  for (const s of list as Array<Record<string, unknown>>) {
    const clauses = Array.isArray(s?.clauses) ? (s.clauses as unknown[]).map(readClause) : [];
    if (typeof s?.number !== 'number' || typeof s.title !== 'string' || clauses.some((c) => c === null)) return null;
    out.push({ number: s.number, title: s.title, clauses: clauses as Clause[] });
  }
  return out.length ? out : null;
}

export function loadContract(get: (path: string) => Promise<unknown>): Promise<void> {
  loading ??= get('/api/contract')
    .then((raw) => {
      failures = 0;
      const read = readContract(raw);
      if (!read || JSON.stringify(read) === JSON.stringify(CONTRACT)) return;
      CONTRACT.splice(0, CONTRACT.length, ...read);
      for (const cb of listeners) cb();
    })
    .catch(() => {
      loading = null;
      failures += 1;
      window.clearTimeout(again);
      again = window.setTimeout(() => void loadContract(get), Math.min(RETRY_MAX_MS, RETRY_MS * 2 ** Math.min(failures - 1, 4)));
    });
  return loading;
}

export function watchContract(cb: () => void): () => void {
  listeners.add(cb);
  return () => listeners.delete(cb);
}

export function sectionOf(clause: string): number {
  return Number(clause.split('.')[0]) || 0;
}
