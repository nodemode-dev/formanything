import type { ShellContext } from '../../shell';

export type ItemState = 'todo' | 'doing' | 'done' | 'stuck' | 'proposed';

export interface Item {
  title: string;
  detail: string;
  state: ItemState;
  round?: number;
  evidence?: string;
}

export interface Review {
  round: number;
  when: string;
  notes: string;
}

export interface Rounds {
  current: number;
  total: number;
  done: number;
  all_done: boolean;
  reviewed: boolean;
  proposed: number;
  next_ready: number;
  can_start: boolean;
  blocked: string;
  found: number;
}

export interface Brief {
  idea: string;
  words: string;
  name: string;
  id: string;
  kind: string;
  summary: string;
  instead_of: string;
  who_for: string;
  rules: string;
  items: Item[];
  state: 'draft' | 'settled';
  project: string | null;
  revision: number;
  updated_at: string | null;
  created_at: string | null;
  missing: string[];
  round?: number;
  reviews?: Review[];
  rounds?: Rounds;
}

export type TextField = 'words' | 'name' | 'id' | 'kind' | 'summary' | 'instead_of' | 'who_for' | 'rules';

export interface ItemChange {
  action: 'add' | 'edit' | 'move' | 'remove' | 'state';
  index?: number;
  title?: string;
  detail?: string;
  state?: ItemState;
  to?: number;
}

const KEY = 'formanything.idea';
const IDEA_RE = /^i[a-z0-9]{6,15}$/;

export interface Model {
  current(): Brief | null;
  watch(cb: (b: Brief | null) => void): () => void;
  ensure(words: string): Promise<string>;
  write(fields: Partial<Record<TextField, string>>, words: string, to?: string | null): Promise<Brief>;
  item(change: ItemChange, words: string, to?: string | null): Promise<Brief>;
  select(id: string | null): Promise<void>;
  reload(): Promise<void>;
  startFor(project: string): Promise<Brief>;
  settle(): Promise<Brief>;
  reopen(): Promise<Brief>;
  person(act: PersonAct, body?: Record<string, number>, guess?: Brief): Promise<{ brief: Brief; ticked?: number[] }>;
}

export type PersonAct = 'accept' | 'drop' | 'order' | 'round' | 'tick-found';

function stored(): string | null {
  try {
    const v = localStorage.getItem(KEY);
    return v && IDEA_RE.test(v) ? v : null;
  } catch {
    return null;
  }
}

function remember(id: string | null): void {
  try {
    if (id) localStorage.setItem(KEY, id);
    else localStorage.removeItem(KEY);
  } catch {
    return;
  }
}

export function model(ctx: ShellContext, keep = true): Model {
  let shown: Brief | null = null;
  let starting: Promise<string> | null = null;
  let wanted = keep ? stored() : null;
  const store = (id: string | null): void => {
    if (keep) remember(id);
  };
  const watchers = new Set<(b: Brief | null) => void>();
  const tell = (): void => {
    for (const cb of watchers) cb(shown);
  };
  const take = (b: Brief): Brief => {
    if (wanted !== b.idea) return b;
    if (shown && shown.idea === b.idea && b.revision < shown.revision) return shown;
    shown = b;
    tell();
    return b;
  };
  const path = (id: string, rest = ''): string => `/api/ideas/${encodeURIComponent(id)}${rest}`;

  async function ensure(words: string): Promise<string> {
    if (shown) return shown.idea;
    starting ??= ctx.engine.post<{ brief: Brief }>('/api/ideas', { words }).then((got) => {
      wanted = got.brief.idea;
      store(wanted);
      take(got.brief);
      return got.brief.idea;
    }).finally(() => {
      starting = null;
    });
    return starting;
  }

  async function reload(): Promise<void> {
    const id = wanted;
    if (!id) return;
    try {
      const got = await ctx.engine.get<{ brief: Brief }>(path(id));
      take(got.brief);
    } catch {
      if (wanted === id && !shown) {
        wanted = null;
        store(null);
        tell();
      }
    }
  }

  return {
    current: () => shown,
    watch(cb) {
      watchers.add(cb);
      cb(shown);
      return () => watchers.delete(cb);
    },
    ensure,
    async write(fields, words, to) {
      const id = to ?? await ensure(words);
      return take((await ctx.engine.post<{ brief: Brief }>(path(id), fields)).brief);
    },
    async item(change, words, to) {
      const id = to ?? await ensure(words);
      return take((await ctx.engine.post<{ brief: Brief }>(path(id, '/items'), change)).brief);
    },
    async select(id) {
      wanted = id;
      store(id);
      shown = null;
      if (!id) {
        tell();
        return;
      }
      await reload();
    },
    reload,
    async startFor(project) {
      const got = await ctx.engine.post<{ brief: Brief }>('/api/ideas', { project });
      wanted = got.brief.idea;
      store(wanted);
      shown = null;
      return take(got.brief);
    },
    async settle() {
      if (!shown) throw new Error('no brief');
      return take((await ctx.engine.post<{ brief: Brief }>(path(shown.idea, '/settle'))).brief);
    },
    async reopen() {
      if (!shown) throw new Error('no brief');
      return take((await ctx.engine.post<{ brief: Brief }>(path(shown.idea, '/reopen'))).brief);
    },
    async person(act, body, guess) {
      if (!shown) throw new Error('no brief');
      const id = shown.idea;
      const before = shown;
      if (guess && guess.idea === id) {
        shown = { ...guess, revision: before.revision + 0.5 };
        tell();
      }
      try {
        const got = await ctx.engine.post<{ brief: Brief; ticked?: number[] }>(path(id, `/${act}`), body ?? {});
        take(got.brief);
        return got;
      } catch (err) {
        if (guess && shown?.idea === id) {
          shown = before;
          tell();
          await reload();
        }
        throw err;
      }
    },
  };
}
