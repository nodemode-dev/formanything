import { storage } from './storage';

const KEPT = 'formanything.focus';
const DOCK = '.ft-dock';
const TOWARD_DOCK = '.ft-dock, .ft-consent, .ft-tour, [data-status="dock"]';
const PALETTE = '.fa-palette-root';

type Place = 'dock' | 'window';

export interface FocusHooks {
  dockOpen(): boolean;
  isDockChord(event: KeyboardEvent): boolean;
}

export interface FocusKeeper {
  wantDock(): void;
  dockClosed(): void;
}

const inDock = (node: EventTarget | null): boolean => node instanceof Element && node.closest(DOCK) !== null;

const shown = (node: HTMLElement | null): node is HTMLElement => !!node && node.isConnected && node.getClientRects().length > 0;

export function keepFocus(hooks: FocusHooks): FocusKeeper {
  let place: Place = storage.get(KEPT) === 'dock' ? 'dock' : 'window';
  let tabbing = false;
  let last: HTMLElement | null = null;

  const want = (next: Place): void => {
    if (next === place) return;
    place = next;
    storage.set(KEPT, next);
  };

  const giveBack = (): void => {
    const pane = document.querySelector<HTMLElement>('.fa-pane[data-active]');
    const to = shown(last) && !inDock(last) ? last : pane;
    to?.focus({ preventScroll: true });
  };

  window.addEventListener('pointerdown', (e) => {
    want(e.target instanceof Element && e.target.closest(TOWARD_DOCK) ? 'dock' : 'window');
  }, true);

  window.addEventListener('keydown', (e) => {
    if (e.key === 'Tab') tabbing = true;
    if (e.target instanceof Element && e.target.closest(`${PALETTE}, .ft-consent`)) return;
    if (hooks.isDockChord(e)) want(hooks.dockOpen() ? 'window' : 'dock');
    else want(inDock(e.target) ? 'dock' : 'window');
  }, true);

  window.addEventListener('keyup', () => {
    tabbing = false;
  }, true);

  document.addEventListener('focusin', (e) => {
    if (!inDock(e.target)) {
      if (e.target instanceof HTMLElement && e.target !== document.body) last = e.target;
      return;
    }
    if (tabbing) want('dock');
    if (place === 'window') giveBack();
  });

  return {
    wantDock: () => want('dock'),
    dockClosed: () => {
      want('window');
      const now = document.activeElement;
      if (!now || now === document.body || inDock(now)) giveBack();
    },
  };
}
