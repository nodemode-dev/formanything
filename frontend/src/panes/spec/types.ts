export type SectionKey = 'goal' | 'non_goals' | 'audience' | 'instead_of' | 'features' | 'open_questions' | 'statement' | 'sources' | 'borrowed';
export type ItemState = 'done' | 'todo' | 'warn' | 'fail';

export interface Section {
  key: SectionKey;
  title: string;
  path: string;
  file_exists: boolean;
  present: boolean;
  text: string;
  base: string;
  placeholder: boolean;
}

export interface CheckItem {
  key: string;
  label: string;
  state: ItemState;
  detail: string;
  section: SectionKey | null;
  registry: boolean;
}

export interface SpecRead {
  id: string;
  folder: string;
  spec: { path: string; exists: boolean };
  provenance: { path: string; exists: boolean };
  sources: { source: string; read: string | null; established: string | null; text: string }[];
  borrowed: { part: string; repository: string | null; path: string | null; commit: string | null; licence: string | null; used_for: string | null }[];
  sections: Section[];
  checklist: CheckItem[];
  undo: { count: number; section: SectionKey | null; at: number | null };
}

export interface WriteAnswer {
  section: SectionKey;
  changed?: boolean;
  text: string;
  base: string;
  undo: number;
}

export const SECTION_KEYS: SectionKey[] = ['goal', 'non_goals', 'audience', 'instead_of', 'features', 'open_questions', 'statement', 'sources', 'borrowed'];
export const CHECK_KEYS = ['instead_of', 'statement', 'borrowed', 'sources', 'goal', 'non_goals', 'audience', 'features'] as const;
export const ALT_MAX = 60;
