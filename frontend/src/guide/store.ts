import type { AgentProgram, ShellContext } from '../shell';
import { PROGRAMS } from './strings';
import { engine } from '../engine';

export interface Stage { key: string; title: string; state: string; said: string; number?: number; step?: string | null }
export interface Item { number: number; title: string; detail: string; state: string; round?: number; evidence?: string }
export interface KitFixes { count: number; sentence: string; stage: string }
export interface Next {
  key: string;
  action: 'hand' | 'pane' | 'fault' | 'done';
  stage: string | null;
  pane: string | null;
  sentence: string;
  item: number | null;
  step: string | null;
  also: string | null;
  offer_brief?: boolean;
}
export interface Path { id: string; name: string; brief: { idea: string; state: string; missing: string[]; round?: number } | null; stages: Stage[]; items: Item[]; next: Next; kit_fixes?: KitFixes | null }
export interface PromptBody { stage: string; item?: number | null; step?: string | null; did?: string; saw?: string; expected?: string }

const AGENT_KEY = 'formanything.guide.agent';
const READ_WAIT_MS = 20000;
const SOON_MS = 250;
const EVENTS = ['idea', 'project.checked', 'build.step', 'build.ended', 'spec', 'submit', 'projects'];

type Listener = () => void;

function storedAgent(): AgentProgram {
  try {
    const got = localStorage.getItem(AGENT_KEY);
    return PROGRAMS.includes(got as AgentProgram) ? (got as AgentProgram) : 'claude';
  } catch {
    return 'claude';
  }
}

export const guide = {
  id: '',
  missing: false,
  data: null as Path | null,
  error: '',
  agent: storedAgent(),
  listeners: new Set<Listener>(),
};

let ctxRef: ShellContext | null = null;
let token = 0;
let timer = 0;

function tell(): void {
  for (const cb of guide.listeners) cb();
}

async function load(): Promise<void> {
  const ctx = ctxRef;
  if (!ctx) return;
  const p = ctx.projects.current();
  const id = p?.id ?? '';
  if (id !== guide.id) {
    guide.id = id;
    guide.data = null;
    guide.error = '';
  }
  guide.missing = !!p && !p.exists;
  const mine = ++token;
  if (!id || guide.missing) {
    tell();
    return;
  }
  try {
    const got = await ctx.engine.get<Path>(`/api/projects/${encodeURIComponent(id)}/stages`, READ_WAIT_MS);
    if (mine !== token) return;
    guide.data = got && Array.isArray(got.stages) ? got : null;
    guide.error = '';
  } catch (err) {
    if (mine !== token) return;
    guide.error = err instanceof Error ? err.message : String(err);
  }
  tell();
}

export function soon(): void {
  window.clearTimeout(timer);
  timer = window.setTimeout(() => void load(), SOON_MS);
}

export function watchGuide(ctx: ShellContext, cb: Listener): () => void {
  guide.listeners.add(cb);
  if (!ctxRef) {
    ctxRef = ctx;
    ctx.projects.watch(() => {
      if ((ctx.projects.current()?.id ?? '') !== guide.id) void load();
      else soon();
    });
    for (const name of EVENTS) ctx.live.on(name, () => soon());
    ctx.live.on(ctx.live.opened, () => soon());
    void load();
  }
  return () => guide.listeners.delete(cb);
}

export function setAgent(agent: AgentProgram): void {
  guide.agent = agent;
  try {
    localStorage.setItem(AGENT_KEY, agent);
  } catch {
    return;
  } finally {
    tell();
  }
}

export async function stageText(ctx: ShellContext, id: string, body: PromptBody): Promise<string> {
  const clean: Record<string, unknown> = { stage: body.stage };
  for (const key of ['item', 'step', 'did', 'saw', 'expected'] as const) {
    const v = body[key];
    if (v !== undefined && v !== null && v !== '') clean[key] = v;
  }
  const got = await ctx.engine.post<{ text: string }>(`/api/projects/${encodeURIComponent(id)}/stages/prompt`, clean, READ_WAIT_MS);
  return got.text;
}

export async function signedIn(agent: AgentProgram): Promise<boolean | null> {
  try {
    const got = await engine.read<{ programs?: Partial<Record<AgentProgram, { signedIn?: boolean | null; installed?: boolean }>> }>('/api/agents/status', READ_WAIT_MS);
    const row = got.programs?.[agent];
    return row && row.installed !== false ? (row.signedIn ?? null) : null;
  } catch {
    return null;
  }
}

export async function handText(ctx: ShellContext, text: string, agent: AgentProgram = guide.agent): Promise<boolean> {
  return ctx.dock.program(agent, text);
}

export async function handStage(ctx: ShellContext, id: string, body: PromptBody): Promise<boolean> {
  return handText(ctx, await stageText(ctx, id, body));
}

export async function tick(ctx: ShellContext, id: string, item: number, state: string): Promise<void> {
  await ctx.engine.post(`/api/projects/${encodeURIComponent(id)}/stages/item`, { item, state });
  soon();
}
