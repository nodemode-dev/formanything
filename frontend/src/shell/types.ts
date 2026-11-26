import type { EngineStatus } from '../engine';

export interface PaneDef {
  id: string;
  title: string;
  icon: string;
  order: number;
  mount(el: HTMLElement, ctx: ShellContext): void | (() => void);
}

export interface ShellContext {
  engine: {
    get<T>(path: string, timeoutMs?: number): Promise<T>;
    post<T>(path: string, body?: unknown, timeoutMs?: number): Promise<T>;
    del<T>(path: string): Promise<T>;
    address(): string;
    watch(cb: (s: EngineStatus) => void): () => void;
  };
  openPane(id: string): void;
  version: string;
}
