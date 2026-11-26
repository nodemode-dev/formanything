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
    get<T>(path: string): Promise<T>;
    post<T>(path: string, body?: unknown): Promise<T>;
    address(): string;
    watch(cb: (s: EngineStatus) => void): () => void;
  };
  openPane(id: string): void;
  version: string;
}
