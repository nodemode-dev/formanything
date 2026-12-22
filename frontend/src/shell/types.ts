import type { EngineStatus } from '../engine';
import type { PaneArgs } from './bus';
import type { ProjectsApi } from './projects';
import type { ChecksApi } from './checks';
import type { LiveApi } from './live';
import type { SettingsApi } from './settings';
import type { CommandsApi } from './commands';
import type { WorkspaceApi } from '../workspace/api';

export type PaneGroup = 'studio' | 'steps' | 'foot';
export type PanePlace = 'studio' | 'step' | 'popout';

export interface PaneDef {
  id: string;
  title: string;
  icon: string;
  order: number;
  group?: PaneGroup;
  place?: PanePlace;
  mount(el: HTMLElement, ctx: ShellContext): void | (() => void);
}

export type DockSide = 'bottom' | 'right';
export type InstallKind = 'claude' | 'codex' | 'cursor' | 'antigravity' | 'grok' | 'opencode' | 'ollama';

export interface DockApi {
  open(): void;
  toggle(): void;
  isOpen(): boolean;
  claude(prompt?: string): Promise<boolean>;
  program(kind: 'claude' | 'codex' | 'cursor' | 'antigravity' | 'grok', text?: string): Promise<boolean>;
  install(kind: InstallKind): Promise<boolean>;
  assistant(): void;
  tour(): boolean;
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
    read<T>(path: string, timeoutMs?: number): Promise<T>;
    post<T>(path: string, body?: unknown, timeoutMs?: number): Promise<T>;
    del<T>(path: string): Promise<T>;
    address(): string;
    watch(cb: (s: EngineStatus) => void): () => void;
  };
  openPane(id: string, args?: PaneArgs): void;
  hasPane(id: string): boolean;
  onOpen(id: string, cb: (args: PaneArgs) => void): () => void;
  workspace: WorkspaceApi;
  projects: ProjectsApi;
  checks: ChecksApi;
  live: LiveApi;
  settings: SettingsApi;
  commands: CommandsApi;
  dock: DockApi;
  version: string;
}
