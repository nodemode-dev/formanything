export type Verdict = 'take' | 'read' | 'review';

export interface Offers {
  manifest: boolean;
  mcp: boolean;
  tools: number | null;
  skills: boolean;
  skill_count: number | null;
  dock: boolean | null;
  dock_tabs: number | null;
  extensions: boolean | null;
}

export interface Release {
  version: string | null;
  tag: string;
  published: string | null;
  url: string | null;
}

export interface FamilyApp {
  id: string;
  name: string | null;
  kind: string | null;
  summary: string | null;
  licence: string | null;
  repository: string;
  github: string;
  release: Release | null;
  offers: Offers;
  source: { tag: string; commit: string | null; path: string; current: boolean } | null;
}

export interface FamilyList {
  url: string;
  from: 'network' | 'cache' | 'none';
  reachable: boolean | null;
  message: string;
  fetched_at: string | null;
  count: number;
  apps: FamilyApp[];
}

export interface FolderRight {
  path: string;
  file: string | null;
  licence: string;
  verdict: Verdict;
  reason: string;
}

export interface RightRow {
  app: string;
  licence: string | null;
  verdict: Verdict;
  reason: string;
  folders: FolderRight[];
}

export interface Rights {
  id: string;
  licence: string | null;
  accepted: boolean;
  note: string | null;
  rule: string;
  counts: Record<Verdict, number>;
  apps: RightRow[];
}

export interface Source {
  app: string;
  name: string | null;
  repository: string | null;
  tag: string | null;
  release_tag: string | null;
  commit: string | null;
  by: string | null;
  origin: string | null;
  files: number | null;
  bytes: number | null;
  fetched_at: string | null;
  licence: string | null;
  licences: { path: string; file: string; licence: string | null }[] | null;
  path: string;
  present: boolean;
}

export interface Sources {
  root: string;
  clones: string | null;
  sources: Source[];
}

export interface Hit {
  line: number;
  text: string;
  shown?: string;
  before?: { line: number; text: string }[];
  after?: { line: number; text: string }[];
}

export interface HitFile {
  app: string;
  tag: string | null;
  commit: string | null;
  path: string;
  matches: Hit[];
}

export interface SearchAll {
  query: string;
  files_searched: number;
  match_count: number;
  truncated: boolean;
  files: HitFile[];
}
