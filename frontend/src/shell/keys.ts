import { byKey } from './commands';
import { onMac } from './platform';
import type { Keys } from './commands';
import { closeMenus } from './menubar';

const DOCK = '.ft-dock, .ft-consent, .ft-tour';
const BUSY = 'dialog[open], .ft-tour:not([hidden])';
const ASKING = '.ft-consent, .ft-tour';
const TERMINAL = '.ft-term';
const TYPING = 'input, textarea, select, [contenteditable]:not([contenteditable="false"])';

function composes(ev: KeyboardEvent, at: Element | null): boolean {
  return onMac() && ev.altKey && !ev.metaKey && !ev.ctrlKey && !!at?.closest(TYPING);
}

export function inTerminal(k: Keys): boolean {
  return !!k.mod && !k.alt && !k.shift && (onMac() || k.code === 'Comma');
}

export function passes(ev: KeyboardEvent): boolean {
  const cmd = byKey(ev);
  if (!cmd?.keys || cmd.owner === 'dock') return false;
  const at = ev.target instanceof Element ? ev.target : null;
  if (at?.closest(ASKING)) return false;
  if (at?.closest(TERMINAL)) return inTerminal(cmd.keys);
  return !composes(ev, at);
}

export interface KeysHooks {
  paletteOpen(): boolean;
  togglePalette(): void;
}

export function mountKeys(hooks: KeysHooks): void {
  document.addEventListener('keydown', (ev) => {
    if (ev.defaultPrevented || ev.isComposing || ev.repeat) return;
    const at = ev.target instanceof Element ? ev.target : null;
    if ((at?.closest(DOCK) && !passes(ev)) || composes(ev, at) || document.querySelector(BUSY)) return;
    const cmd = byKey(ev);
    if (!cmd || cmd.owner === 'dock') return;
    if (hooks.paletteOpen()) {
      if (cmd.id !== 'window.palette') return;
      ev.preventDefault();
      hooks.togglePalette();
      return;
    }
    if (cmd.blocked?.()) return;
    ev.preventDefault();
    closeMenus();
    cmd.run();
  });
}
