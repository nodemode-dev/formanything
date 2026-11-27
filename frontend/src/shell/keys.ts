import { byKey } from './commands';

const DOCK = '.ft-dock, .ft-consent, .ft-tour';
const BUSY = 'dialog[open], .ft-tour:not([hidden])';

export interface KeysHooks {
  paletteOpen(): boolean;
  togglePalette(): void;
}

export function mountKeys(hooks: KeysHooks): void {
  document.addEventListener('keydown', (ev) => {
    if (ev.defaultPrevented || ev.isComposing || ev.repeat) return;
    const at = ev.target instanceof Element ? ev.target : null;
    if (at?.closest(DOCK) || document.querySelector(BUSY)) return;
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
    cmd.run();
  });
}
