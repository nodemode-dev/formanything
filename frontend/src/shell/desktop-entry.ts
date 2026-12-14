import { S } from '../strings';
import { esc, qs } from './dom';

export interface DesktopEntryStatus { outcome: string; appimage: boolean; enabled: boolean; path: string }

const NONE: DesktopEntryStatus = { outcome: 'none', appimage: false, enabled: false, path: '' };
const watchers = new Set<(s: DesktopEntryStatus) => void>();
let known: DesktopEntryStatus = NONE;

async function call<T>(name: string, args?: Record<string, unknown>): Promise<T> {
  const { invoke } = await import('@tauri-apps/api/core');
  return invoke<T>(name, args);
}

export function desktopEntry(): DesktopEntryStatus {
  return known;
}

export function watchDesktopEntry(cb: (s: DesktopEntryStatus) => void): () => void {
  watchers.add(cb);
  return () => watchers.delete(cb);
}

async function refresh(): Promise<DesktopEntryStatus> {
  try {
    known = await call<DesktopEntryStatus>('desktop_entry_status');
  } catch {
    known = NONE;
  }
  watchers.forEach((cb) => cb(known));
  return known;
}

export async function setDesktopEntry(on: boolean): Promise<DesktopEntryStatus> {
  await call('desktop_entry_set', { on });
  return refresh();
}

function notice(): void {
  const T = S.desktopEntry;
  const card = document.createElement('div');
  card.className = 'fa-entry-note';
  card.setAttribute('role', 'status');
  card.innerHTML = `<p>${esc(T.added)}</p><div class="fa-entry-note-acts"><button class="btn" type="button" data-act="remove">${esc(T.remove)}</button><button class="btn primary" type="button" data-act="dismiss">${esc(T.dismiss)}</button></div>`;
  const close = (): void => card.remove();
  qs(card, '[data-act="dismiss"]').addEventListener('click', close);
  qs(card, '[data-act="remove"]').addEventListener('click', () => {
    close();
    void setDesktopEntry(false).catch(() => undefined);
  });
  document.body.append(card);
}

export function mountDesktopEntry(): void {
  if (!('__TAURI_INTERNALS__' in window)) return;
  void refresh().then((s) => {
    if (s.outcome === 'added') notice();
  });
}
