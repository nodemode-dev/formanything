import { find } from './commands';
import type { Keys } from './commands';
import { projects } from './projects';

export const SEP = '-';

export interface SubDef {
  sub: string;
  label: string;
  items: string[];
  empty: string;
}

export type MenuItem = string | SubDef;

export interface MenuDef {
  key: string;
  label: string;
  items: MenuItem[];
}

export interface SystemItem {
  label: string;
  keys: Keys;
  exec: 'undo' | 'redo' | 'cut' | 'copy' | 'paste' | 'selectAll';
  native: 'Undo' | 'Redo' | 'Cut' | 'Copy' | 'Paste' | 'SelectAll';
}

export const M = {
  bar: 'Main menu',
  file: 'File',
  edit: 'Edit',
  view: 'View',
  project: 'Project',
  build: 'Build',
  window: 'Window',
  help: 'Help',
  recent: 'Open Recent',
  noRecent: 'No Recent Projects',
  needProject: 'Open a project first',
  about: 'About FormAnything',
  hide: 'Hide FormAnything',
  quit: 'Quit FormAnything',
  path: (parts: string[]) => parts.join(' › '),
};

export const SYSTEM_ITEMS: Record<string, SystemItem> = {
  'sys:undo': { label: 'Undo', keys: { mod: true, code: 'KeyZ', label: 'Z' }, exec: 'undo', native: 'Undo' },
  'sys:redo': { label: 'Redo', keys: { mod: true, shift: true, code: 'KeyZ', label: 'Z' }, exec: 'redo', native: 'Redo' },
  'sys:cut': { label: 'Cut', keys: { mod: true, code: 'KeyX', label: 'X' }, exec: 'cut', native: 'Cut' },
  'sys:copy': { label: 'Copy', keys: { mod: true, code: 'KeyC', label: 'C' }, exec: 'copy', native: 'Copy' },
  'sys:paste': { label: 'Paste', keys: { mod: true, code: 'KeyV', label: 'V' }, exec: 'paste', native: 'Paste' },
  'sys:select-all': { label: 'Select All', keys: { mod: true, code: 'KeyA', label: 'A' }, exec: 'selectAll', native: 'SelectAll' },
};

const LABELS: Record<string, string> = {
  'go.home': 'Home',
  'go.idea': 'Start from an Idea',
  'go.prefs': 'Preferences',
  'go.docs': 'Docs',
  'go.family': 'Family',
  'go.spec': 'Spec',
  'go.check': 'Check',
  'go.build': 'Build',
  'go.submit': 'Submit',
  'go.project': 'Overview',
  'go.projects': 'Projects',
  'step.brief': 'Brief',
  'go.brief': 'Brief',
  'project.new': 'New App',
  'project.open': 'Open Folder',
  'project.saveCopy': 'Save a Copy',
  'project.close': 'Close Project',
  'project.check': 'Run the Check',
  'agents.claude': 'Claude Code in the Project',
  'window.palette': 'Search',
  'window.dock': 'Agent Dock',
  'window.engine': 'Ask the Engine Again',
  'window.help': 'Help for This Pane',
  'agents.followGo': 'Go Where the Agent Is',
};

export const RECENT_SLOTS = 8;
const RECENT = Array.from({ length: RECENT_SLOTS }, (_, i) => `recent.${i + 1}`);
export const STEP_IDS = ['build.doctor', 'build.install', 'build.install-desktop', 'build.build', 'build.freeze', 'build.cargo-check', 'build.desktop-build'];

export const IN_PROJECT = new Set(['go.project', 'go.brief', 'step.brief', 'go.spec', 'go.check', 'go.build', 'go.submit']);

export const MENUS: MenuDef[] = [
  { key: 'file', label: M.file, items: ['go.home', 'go.projects', SEP, 'project.new', 'go.idea', 'project.open', { sub: 'recent', label: M.recent, items: RECENT, empty: M.noRecent }, SEP, 'project.saveCopy', 'project.close', SEP, 'go.prefs'] },
  { key: 'edit', label: M.edit, items: ['sys:undo', 'sys:redo', SEP, 'sys:cut', 'sys:copy', 'sys:paste', SEP, 'sys:select-all'] },
  { key: 'view', label: M.view, items: ['window.palette', SEP, 'window.theme', 'window.side', 'window.bottom', SEP, 'window.zoomIn', 'window.zoomOut', 'window.actualSize', SEP, 'agents.follow', 'agents.followGo', SEP, 'window.engine'] },
  { key: 'project', label: M.project, items: ['go.project', 'go.brief', 'step.brief', 'go.family', 'go.spec', 'go.check', 'go.build', 'go.submit', SEP, 'project.brief', 'project.review', 'project.check', SEP, 'agents.claude'] },
  { key: 'build', label: M.build, items: [...STEP_IDS, SEP, 'build.all', SEP, 'build.run', 'build.stop'] },
  { key: 'window', label: M.window, items: ['window.minimize', 'window.maximize', SEP, 'window.dock', 'agents.assistant', 'window.dockSide', 'agents.tour'] },
  { key: 'help', label: M.help, items: ['go.docs', 'help.keys', 'help.contract', 'window.help', SEP, 'help.about'] },
];

const SMALL = new Set(['a', 'an', 'the', 'and', 'or', 'of', 'to', 'in', 'on', 'at', 'for', 'with', 'from', 'by', 'as']);

export function titleCase(text: string): string {
  return text
    .split(' ')
    .map((w, i) => (i > 0 && SMALL.has(w) ? w : w.charAt(0).toUpperCase() + w.slice(1)))
    .join(' ');
}

export interface EntryState {
  label: string;
  keys?: Keys;
  why: string;
  hidden: boolean;
}

export function entryState(id: string): EntryState | null {
  const sys = SYSTEM_ITEMS[id];
  if (sys) return { label: sys.label, keys: sys.keys, why: '', hidden: false };
  const cmd = find(id);
  if (!cmd) return null;
  const hidden = !!cmd.hidden?.();
  const label = LABELS[id] ?? cmd.menu?.() ?? titleCase(cmd.title());
  const why = cmd.blocked?.() || (IN_PROJECT.has(id) && !projects.current() ? M.needProject : '');
  return { label, keys: cmd.keys, why, hidden };
}

let parents: Map<string, string[]> | null = null;

export function menuPath(id: string): string {
  if (!parents) {
    const made = new Map<string, string[]>();
    for (const menu of MENUS) {
      for (const item of menu.items) {
        if (typeof item !== 'string') for (const sub of item.items) made.set(sub, made.get(sub) ?? [menu.label, item.label]);
        else if (item !== SEP) made.set(item, made.get(item) ?? [menu.label]);
      }
    }
    parents = made;
  }
  const up = parents.get(id);
  const st = up ? entryState(id) : null;
  return up && st ? M.path([...up, st.label]) : '';
}
