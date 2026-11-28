import type { EngineStatus } from '../engine';
import type { PaneArgs } from './bus';
import type { ProjectsApi } from './projects';
import type { ChecksApi } from './checks';
import type { LiveApi } from './live';
import type { SettingsApi } from './settings';
import type { CommandsApi } from './commands';

export type PaneGroup = 'studio' | 'steps' | 'foot';

export interface PaneDef {
  id: string;
  title: string;
  icon: string;
  order: number;
  group?: PaneGroup;
  mount(el: HTMLElement, ctx: ShellContext): void | (() => void);
}

export type DockSide = 'bottom' | 'right';

export interface DockApi {
  open(): void;
  toggle(): void;
  isOpen(): boolean;
  claude(prompt?: string): Promise<boolean>;
  program(kind: 'claude' | 'codex' | 'cursor' | 'antigravity', text?: string): Promise<boolean>;
  side(): DockSide;
  storedSide(): DockSide;
  canRight(): boolean;
  setSide(side: DockSide): void;
  chord(): string;
  watch(cb: () => void): () => void;
}

export interface ShellContext {
  engine: {
    get<T>(path: string, timeoutMs?: number): Promise<T>;
    post<T>(path: string, body?: unknown, timeoutMs?: number): Promise<T>;
    del<T>(path: string): Promise<T>;
    address(): string;
    watch(cb: (s: EngineStatus) => void): () => void;
  };
  openPane(id: string, args?: PaneArgs): void;
  onOpen(id: string, cb: (args: PaneArgs) => void): () => void;
  projects: ProjectsApi;
  checks: ChecksApi;
  live: LiveApi;
  settings: SettingsApi;
  commands: CommandsApi;
  dock: DockApi;
  version: string;
}
