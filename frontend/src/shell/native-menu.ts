import { run } from './commands';
import type { Keys } from './commands';
import { onMac } from './platform';
import { entryState, M, MENUS, SEP, SYSTEM_ITEMS } from './menus';
import type { MenuItem as Item } from './menus';

type Api = typeof import('@tauri-apps/api/menu');
type Made = Awaited<ReturnType<Api['MenuItem']['new']>>;

export const wantsNativeMenus = (): boolean => '__TAURI_INTERNALS__' in window && onMac();

const NAMED: Record<string, string> = { Comma: ',', Period: '.', Slash: '/', Backslash: '\\', Minus: '-', Equal: '=', BracketLeft: '[', BracketRight: ']', Semicolon: ';', Quote: "'" };

export function accelerator(k: Keys | undefined): string | null {
  if (!k || !k.mod || k.alt) return null;
  let key = '';
  if (/^Key[A-Z]$/.test(k.code)) key = k.code.slice(3);
  else if (/^Digit[0-9]$/.test(k.code)) key = k.code.slice(5);
  else if (/^F([1-9]|1[0-2])$/.test(k.code)) key = k.code;
  else key = NAMED[k.code] ?? '';
  if (!key) return null;
  return ['CmdOrCtrl', k.shift ? 'Shift' : '', key].filter(Boolean).join('+');
}

interface Live {
  id: string;
  item: Made;
  text: string;
  enabled: boolean;
}

const IN_APP_MENU = new Set(['go.prefs', 'help.about']);
const live: Live[] = [];
let made = 0;
let recentMenu: Awaited<ReturnType<Api['Submenu']['new']>> | null = null;
let recentShown = '';
let api: Api | null = null;

async function commandItem(id: string): Promise<Made | null> {
  const st = entryState(id);
  if (!st || !api) return null;
  const acc = accelerator(st.keys);
  const opts = { id: `fa:${id}`, text: st.label, enabled: !st.why, action: () => void run(id) };
  let item: Made;
  try {
    item = await api.MenuItem.new(acc ? { ...opts, accelerator: acc } : opts);
  } catch {
    item = await api.MenuItem.new(opts);
  }
  live.push({ id, item, text: st.label, enabled: !st.why });
  return item;
}

async function recentItems(ids: string[]): Promise<unknown[]> {
  const out: unknown[] = [];
  for (const id of ids) {
    const st = entryState(id);
    if (!st || st.hidden || !api) continue;
    out.push(await api.MenuItem.new({ id: `fa:${id}:${++made}`, text: st.label, enabled: !st.why, action: () => void run(id) }));
  }
  if (!out.length && api) out.push(await api.MenuItem.new({ id: 'fa:recent-none', text: M.noRecent, enabled: false }));
  return out;
}

function recentKey(ids: string[]): string {
  return ids.map((id) => {
    const st = entryState(id);
    return st && !st.hidden ? `${st.label}|${st.why}` : '';
  }).join('\n');
}

async function make(item: Item): Promise<unknown> {
  if (!api) return null;
  if (item === SEP) return api.PredefinedMenuItem.new({ item: 'Separator' });
  if (typeof item !== 'string') {
    recentShown = recentKey(item.items);
    recentMenu = await api.Submenu.new({ text: item.label, items: (await recentItems(item.items)) as never[] });
    return recentMenu;
  }
  const sys = SYSTEM_ITEMS[item];
  if (sys) return api.PredefinedMenuItem.new({ item: sys.native, text: sys.label });
  return commandItem(item);
}

function tidy(items: unknown[], defs: Item[]): unknown[] {
  const out: unknown[] = [];
  let sep: unknown = null;
  items.forEach((it, i) => {
    if (!it) return;
    if (defs[i] === SEP) {
      if (out.length) sep = it;
      return;
    }
    if (sep) out.push(sep);
    sep = null;
    out.push(it);
  });
  return out;
}

export async function buildNativeMenus(): Promise<void> {
  api = await import('@tauri-apps/api/menu');
  const top: unknown[] = [];
  const app = [
    await api.PredefinedMenuItem.new({ item: { About: { name: 'FormAnything', license: 'GPL-3.0-only' } }, text: M.about }),
    await api.PredefinedMenuItem.new({ item: 'Separator' }),
    await commandItem('go.prefs'),
    await api.PredefinedMenuItem.new({ item: 'Separator' }),
    await api.PredefinedMenuItem.new({ item: 'Hide', text: M.hide }),
    await api.PredefinedMenuItem.new({ item: 'HideOthers' }),
    await api.PredefinedMenuItem.new({ item: 'ShowAll' }),
    await api.PredefinedMenuItem.new({ item: 'Separator' }),
    await api.PredefinedMenuItem.new({ item: 'Quit', text: M.quit }),
  ].filter(Boolean);
  top.push(await api.Submenu.new({ text: 'FormAnything', items: app as never[] }));
  for (const def of MENUS) {
    const defs = def.items.filter((i) => typeof i !== 'string' || !IN_APP_MENU.has(i));
    const items = tidy(await Promise.all(defs.map(make)), defs);
    const tail = def.key === 'view' ? [await api.PredefinedMenuItem.new({ item: 'Separator' }), await api.PredefinedMenuItem.new({ item: 'Minimize' }), await api.PredefinedMenuItem.new({ item: 'Fullscreen' })] : [];
    top.push(await api.Submenu.new({ text: def.label, items: [...items, ...tail] as never[] }));
  }
  const menu = await api.Menu.new({ items: top as never[] });
  await menu.setAsAppMenu();
}

let queued = false;

export function refreshNativeMenus(): void {
  if (!api || queued) return;
  queued = true;
  requestAnimationFrame(() => {
    queued = false;
    void paintNative();
  });
}

async function paintNative(): Promise<void> {
  for (const row of live) {
    const st = entryState(row.id);
    if (!st) continue;
    const enabled = !st.why;
    if (row.text !== st.label) {
      row.text = st.label;
      await row.item.setText(st.label).catch(() => undefined);
    }
    if (row.enabled !== enabled) {
      row.enabled = enabled;
      await row.item.setEnabled(enabled).catch(() => undefined);
    }
  }
  const def = MENUS.flatMap((m) => m.items).find((i): i is Exclude<Item, string> => typeof i !== 'string');
  if (!def || !recentMenu) return;
  const key = recentKey(def.items);
  if (key === recentShown) return;
  recentShown = key;
  try {
    const old = await recentMenu.items();
    for (const it of old) await recentMenu.remove(it as never);
    await recentMenu.append((await recentItems(def.items)) as never[]);
  } catch {
    recentShown = '';
  }
}
