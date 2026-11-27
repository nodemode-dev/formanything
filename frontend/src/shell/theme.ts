import { storage } from './storage';
import { icon } from '../icons';
import { qs, setAttr, setHtml } from './dom';
import { S } from '../strings';
import { settings } from './settings';

export type ThemeMode = 'dark' | 'light';
export const THEME_KEY = 'formanything.theme';

export function themeMode(): ThemeMode {
  return document.documentElement.dataset.theme === 'light' ? 'light' : 'dark';
}

function paintSwitch(): void {
  const btn = qs<HTMLButtonElement>(document, '[data-action="theme"]');
  const dark = themeMode() === 'dark';
  setHtml(btn, icon(dark ? 'sun' : 'moon'));
  const label = dark ? S.shell.toLight : S.shell.toDark;
  setAttr(btn, 'title', label);
  setAttr(btn, 'aria-label', label);
  setAttr(btn, 'aria-pressed', dark ? 'false' : 'true');
}

export function setTheme(mode: ThemeMode, save = true): void {
  if (save && settings.state().values?.theme !== mode) void settings.set({ theme: mode }).catch(() => undefined);
  if (mode === themeMode()) return;
  const root = document.documentElement;
  root.dataset.theme = mode;
  root.style.colorScheme = mode;
  storage.set(THEME_KEY, mode);
  paintSwitch();
}

export function toggleTheme(): void {
  setTheme(themeMode() === 'light' ? 'dark' : 'light');
}

export function mountThemeSwitch(): void {
  paintSwitch();
  qs(document, '[data-action="theme"]').addEventListener('click', toggleTheme);
  window.addEventListener('storage', (ev) => {
    if (ev.key === THEME_KEY && (ev.newValue === 'light' || ev.newValue === 'dark')) setTheme(ev.newValue, false);
  });
  settings.watch((st) => {
    const mode = st.values?.theme;
    if (mode === 'light' || mode === 'dark') setTheme(mode, false);
  });
}
