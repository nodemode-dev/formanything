export type StepId = 'overview' | 'brief' | 'family' | 'spec' | 'check' | 'build' | 'submit';
export type StepState = 'none' | 'todo' | 'doing' | 'done' | 'failed' | 'stuck' | 'blocked';
export type BottomTab = 'problems' | 'build' | 'activity';

export interface TabSpec {
  id: string;
  title: string;
  count?: boolean;
}

export interface ColumnSpec {
  tabs?: TabSpec[];
  title?: string;
}

export interface ColumnsSpec {
  key: string;
  left?: ColumnSpec | false;
  centre?: ColumnSpec;
  right?: ColumnSpec | false;
}

export interface Panel {
  el: HTMLElement;
  head: HTMLElement;
  acts: HTMLElement;
  body(tabId?: string): HTMLElement;
  select(tabId: string): void;
  selected(): string;
  count(tabId: string, n: number | null): void;
  onSelect(cb: (tabId: string) => void): () => void;
}

export interface Columns {
  left: Panel | null;
  centre: Panel;
  right: Panel | null;
}

export interface BottomApi {
  tab(id: BottomTab): HTMLElement;
  acts(id: BottomTab): HTMLElement;
  selected(): BottomTab;
  show(id?: BottomTab): void;
  hide(): void;
  toggle(): void;
  isOpen(): boolean;
  count(id: BottomTab, n: number | null): void;
}

export interface WorkspaceApi {
  columns(el: HTMLElement, spec: ColumnsSpec): Columns;
  bottom: BottomApi;
  mark(step: StepId, state: StepState | null): void;
}
