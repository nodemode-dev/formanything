import text from '../../../kit/CONTRACT.md?raw';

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

const HEAD = /^## (\d+)\. (.+)$/;
const ITEM = /^- \*\*(\d+)\.(\d+)\*\* (MUST|SHOULD), ([a-z ,]+)\. (.*)$/;

function plain(md: string): string {
  return md.replace(/\*\*/g, '').replace(/`/g, '').trim();
}

function parse(source: string): Section[] {
  const sections: Section[] = [];
  let at: Section | null = null;
  let last: Clause | null = null;
  for (const line of source.split(/\r?\n/)) {
    const head = HEAD.exec(line);
    if (head) {
      at = { number: Number(head[1]), title: plain(head[2]), clauses: [] };
      sections.push(at);
      last = null;
      continue;
    }
    if (line.startsWith('## ')) {
      at = null;
      last = null;
      continue;
    }
    const item = ITEM.exec(line);
    if (item && at) {
      const how = item[4];
      last = {
        number: `${item[1]}.${item[2]}`,
        section: Number(item[1]),
        level: item[3] as Level,
        tool: how.includes('tool'),
        review: how.includes('review'),
        text: plain(item[5]),
      };
      at.clauses.push(last);
      continue;
    }
    if (last && /^\s{2,}\S/.test(line)) last.text = `${last.text} ${plain(line)}`;
    else if (!line.trim()) last = null;
  }
  return sections.filter((s) => s.clauses.length);
}

export const CONTRACT: Section[] = parse(text);

const listeners = new Set<() => void>();
let loading: Promise<void> | null = null;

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
      const read = readContract(raw);
      if (!read || JSON.stringify(read) === JSON.stringify(CONTRACT)) return;
      CONTRACT.splice(0, CONTRACT.length, ...read);
      for (const cb of listeners) cb();
    })
    .catch(() => {
      loading = null;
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
