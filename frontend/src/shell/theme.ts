import { storage } from './storage';
import { icon } from '../icons';
import { qs, setAttr, setHtml } from './dom';
import { S } from '../strings';
import { settings } from './settings';

export type ThemeMode = 'dark' | 'light';
export const THEME_KEY = 'formanything.theme';
export const ACCENT_KEY = 'formanything.accent';
export const DEFAULT_THEME = 'form-dark';
export const SPECTRUM = 'spectrum';
export const DEFAULT_ACCENT = SPECTRUM;

export interface ThemeDef { id: string; label: string; light?: boolean; oled?: boolean }

export const THEMES: ThemeDef[] = [
  { id: 'form-dark', label: 'FORM-DARK', oled: true },
  { id: 'studio', label: 'Studio Dark' },
  { id: 'nodemode-dark', label: 'NodeMode Dark' },
  { id: 'light', label: 'Light', light: true },
  { id: 'harbor-dark', label: 'Harbor Dark' },
  { id: 'midnight', label: 'Midnight Blue' },
  { id: 'forest', label: 'Forest' },
  { id: 'ember', label: 'Ember' },
  { id: 'violet', label: 'Violet Haze' },
  { id: 'slate', label: 'Slate' },
  { id: 'mono', label: 'Mono Ink' },
  { id: 'sand', label: 'Sand', light: true },
  { id: 'ocean', label: 'Deep Ocean' },
  { id: 'rose', label: 'Rose Noir' },
  { id: 'terminal', label: 'Terminal Green' },
  { id: 'contrast', label: 'High Contrast' },
  { id: 'amoled', label: 'AMOLED Black', oled: true },
  { id: 'paper', label: 'Paper', light: true },
  { id: 'mist', label: 'Mist', light: true },
  { id: 'sage', label: 'Sage', light: true },
  { id: 'blossom', label: 'Blossom', light: true },
  { id: 'graphite', label: 'Graphite' },
  { id: 'dusk', label: 'Dusk' },
  { id: 'fjord', label: 'Fjord' },
  { id: 'aurora', label: 'Aurora' },
  { id: 'cocoa', label: 'Cocoa' },
];
const LEGACY: Record<string, string> = { dark: 'studio' };

export function themeId(value: unknown): string {
  const id = typeof value === 'string' ? (LEGACY[value] ?? value) : '';
  return THEMES.some((t) => t.id === id) ? id : DEFAULT_THEME;
}

export function currentTheme(): string {
  return themeId(document.documentElement.dataset.profile);
}

export function themeMode(): ThemeMode {
  return document.documentElement.dataset.theme === 'light' ? 'light' : 'dark';
}

export function accentInk(hex: string): '#000000' | '#ffffff' {
  const n = parseInt(hex.replace('#', '').slice(0, 6), 16);
  if (Number.isNaN(n)) return '#ffffff';
  const lin = (c: number): number => { const s = c / 255; return s <= 0.03928 ? s / 12.92 : ((s + 0.055) / 1.055) ** 2.4; };
  const lum = 0.2126 * lin((n >> 16) & 255) + 0.7152 * lin((n >> 8) & 255) + 0.0722 * lin(n & 255);
  return (lum + 0.05) / 0.05 >= 1.05 / (lum + 0.05) ? '#000000' : '#ffffff';
}

export function accentValue(value: unknown): string {
  return typeof value === 'string' && /^#[0-9a-fA-F]{6}$/.test(value) ? value.toLowerCase() : DEFAULT_ACCENT;
}

export function currentAccent(): string {
  const root = document.documentElement;
  return root.dataset.accent === SPECTRUM ? SPECTRUM : accentValue(root.style.getPropertyValue('--accent-color').trim());
}

export function applyAccent(value: string): void {
  const root = document.documentElement;
  const accent = accentValue(value);
  if (accent === SPECTRUM) {
    if (root.dataset.accent !== SPECTRUM) root.dataset.accent = SPECTRUM;
    root.style.removeProperty('--accent-color');
    root.style.removeProperty('--accent-contrast');
  } else {
    if (root.dataset.accent) delete root.dataset.accent;
    if (root.style.getPropertyValue('--accent-color') !== accent) root.style.setProperty('--accent-color', accent);
    root.style.setProperty('--accent-contrast', accentInk(accent));
  }
  storage.set(ACCENT_KEY, accent);
}

export function setAccent(value: string, save = true): void {
  const accent = accentValue(value);
  if (save && settings.state().values?.accent !== accent) void settings.set({ accent }).catch(() => undefined);
  applyAccent(accent);
}

function paintSwitch(): void {
  const btn = qs<HTMLButtonElement>(document, '[data-action="theme"]');
  const dark = themeMode() === 'dark';
  setHtml(btn, icon(dark ? 'sun' : 'moon'));
  const label = dark ? S.shell.toLight : S.shell.toDark;
  setAttr(btn, 'title', label);
  setAttr(btn, 'aria-label', label);
}

export function setTheme(value: string, save = true): void {
  const id = themeId(value);
  if (save && settings.state().values?.theme !== id) void settings.set({ theme: id }).catch(() => undefined);
  storage.set(THEME_KEY, id);
  if (id === document.documentElement.dataset.profile) return;
  const def = THEMES.find((t) => t.id === id) ?? THEMES[0];
  const mode: ThemeMode = def.light ? 'light' : 'dark';
  const root = document.documentElement;
  root.dataset.profile = id;
  if (root.dataset.theme !== mode) root.dataset.theme = mode;
  root.style.colorScheme = mode;
  if (def.oled) root.setAttribute('data-oled', '');
  else root.removeAttribute('data-oled');
  paintSwitch();
}

export function toggleTheme(): void {
  setTheme(themeMode() === 'light' ? DEFAULT_THEME : 'light');
}

export function mountThemeSwitch(): void {
  paintSwitch();
  qs(document, '[data-action="theme"]').addEventListener('click', toggleTheme);
  window.addEventListener('storage', (ev) => {
    if (ev.key === THEME_KEY && ev.newValue) setTheme(ev.newValue, false);
    if (ev.key === ACCENT_KEY && ev.newValue) applyAccent(ev.newValue);
  });
  settings.watch((st) => {
    const theme = st.values?.theme;
    if (typeof theme === 'string') setTheme(theme, false);
    const accent = st.values?.accent;
    if (typeof accent === 'string') applyAccent(accent);
  });
}
