export type ItemState = 'ready' | 'missing' | 'warn' | 'unknown';

export interface StatusItem {
  key: string;
  state: ItemState;
  value: string;
  detail: string;
  fix: { pane: string | null; file: string | null; line: number | null };
}

export interface CreditValue {
  value: string | null;
  source: string | null;
  given?: boolean;
  confirm?: boolean;
}

export interface RegistryInfo {
  path: string;
  ok: boolean;
  problem: string;
  family: Record<string, string | null>;
}

export interface Prepared {
  folder: string;
  commit: string | null;
  at: string;
  written: string[];
  missing: { file: string; what: string; fix: string | null }[];
  extra: string[];
  in_registry: boolean;
}

export type CheckStatus = 'PASS' | 'FAIL' | 'NOT RUN';

export interface CheckError {
  rule: string;
  message: string;
  file: string;
  line: number;
}

export interface CheckOutcome {
  number: number;
  name: string;
  status: CheckStatus;
  reason: string;
  errors: CheckError[];
  notes: string[];
}

export interface CheckResult {
  by: 'registry' | 'formanything';
  checker: string;
  passed: boolean;
  checks: CheckOutcome[];
  notes: string[];
  folder: string;
  commit: string | null;
  checked_at: string;
  counts: Record<CheckStatus, number>;
  handoff?: HandoffPreview;
}

export interface HandoffPreview {
  ran: boolean;
  ok: boolean;
  problem: string;
  said: string[];
  files: Record<string, string | null>;
  entry: string | null;
}

export interface SubmitStatus {
  id: string;
  name: string | null;
  path: string;
  ready: boolean;
  blocking: string[];
  items: StatusItem[];
  registry: RegistryInfo | null;
  registry_found?: string | null;
  target: string;
  prepared: Prepared | null;
  check: CheckResult | null;
  stale: { prepared: boolean; check: boolean };
  credit: Record<'author' | 'contact' | 'login' | 'repository' | 'origin' | 'fork', CreditValue>;
}

export interface SubmitFiles {
  prepared: Prepared | null;
  files: Record<string, string | null>;
  body?: string | null;
  body_file?: string | null;
}

export interface CommandStep {
  key: string;
  command: string;
  note: string;
  gh: string;
}

export interface SubmitCommands {
  branch: string;
  gh: boolean;
  commands: CommandStep[];
  note: string;
}

export const ITEM_KEYS = [
  'repository', 'commit', 'clean', 'pushed', 'tag', 'version', 'contract', 'entry', 'products_row', 'notice',
  'instead_of', 'clean_room', 'provenance', 'licence', 'names', 'readme', 'screenshot', 'icon', 'changelog', 'credit', 'registry',
] as const;

export const FILE_NAMES = ['submission.json', 'README.md', 'PROVENANCE.md', 'CHANGELOG.md'] as const;
export const FILE_TABS = [...FILE_NAMES, 'body'] as const;
export const AFTER_TABS = ['formcompiler', 'formportal', 'formadaptor'] as const;
export const CHECK_NUMBERS = [1, 2, 3, 4, 5, 6, 7, 8] as const;
export const COMMAND_SLOTS = 10;
