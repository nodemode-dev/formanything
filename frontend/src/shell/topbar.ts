import { qs, setAttr, setHtml, setText } from './dom';
import { watchEngine, watchHeld } from '../engine';
import type { EngineState } from '../engine';
import { announce } from './announce';
import { S } from '../strings';
import { icon } from '../icons';
import { find, keyText, run } from './commands';
import { projects } from './projects';
import { mountMenubar } from './menubar';
import { buildNativeMenus, refreshNativeMenus, wantsNativeMenus } from './native-menu';
import { onPaneChange, onPopout } from './panes';
import { settings } from './settings';
import { mountTitlebar } from './titlebar';

const NOTE_MS = 8000;
const T = {
  home: 'Home',
  search: 'Search',
  dockOpen: 'Close the agent dock',
  dockClosed: 'Open the agent dock',
  prefs: 'Preferences',
  noProject: 'No project open',
  noMenus: 'The menu bar could not be built. Every command is in Search (Cmd+K).',
};
const NATIVE_RETRY_MS = 1000;

let flash: (text: string) => void = () => undefined;

export function flashNote(text: string): void {
  flash(text);
  announce(text, true);
}

function titled(btn: HTMLElement, label: string, id: string): void {
  const keys = find(id)?.keys;
  const text = keys ? `${label} (${keyText(keys)})` : label;
  setAttr(btn, 'title', text);
  setAttr(btn, 'aria-label', label);
}

function mountTools(): void {
  const top = qs(document, '.fa-top');
  const btn = (action: string) => qs<HTMLButtonElement>(top, `.fa-top-r [data-action="${action}"]`);
  setHtml(btn('home'), icon('home'));
  setHtml(btn('palette'), icon('search'));
  setHtml(btn('dock'), icon('terminal'));
  setHtml(btn('prefs'), icon('prefs'));
  titled(btn('home'), T.home, 'go.home');
  titled(btn('palette'), T.search, 'window.palette');
  titled(btn('prefs'), T.prefs, 'go.prefs');
  btn('palette').addEventListener('click', () => run('window.palette'));
  btn('dock').addEventListener('click', () => run('window.dock'));
  btn('prefs').addEventListener('click', () => run('go.prefs'));
  const root = document.documentElement;
  const paintDock = () => {
    const open = root.getAttribute('data-ft-dock') === 'open';
    setAttr(btn('dock'), 'aria-pressed', open ? 'true' : 'false');
    titled(btn('dock'), open ? T.dockOpen : T.dockClosed, 'window.dock');
    refreshNativeMenus();
  };
  new MutationObserver(paintDock).observe(root, { attributes: true, attributeFilter: ['data-ft-dock', 'data-ft-dock-side', 'data-theme'] });
  paintDock();
  onPaneChange((id) => {
    setAttr(btn('home'), 'aria-current', id === 'home' ? 'page' : null);
    refreshNativeMenus();
  });
  setAttr(btn('prefs'), 'aria-haspopup', 'dialog');
  setAttr(btn('prefs'), 'aria-expanded', 'false');
  onPopout((id, open) => {
    if (id === 'prefs') setAttr(btn('prefs'), 'aria-expanded', String(open));
  });
}

function mountNative(): void {
  if (!wantsNativeMenus()) return;
  queueMicrotask(() => {
    buildNativeMenus().catch(() => window.setTimeout(() => void buildNativeMenus().catch(() => flashNote(T.noMenus)), NATIVE_RETRY_MS));
  });
  settings.watch(refreshNativeMenus);
}

export function mountTopBar(goHome: () => void): void {
  for (const el of document.querySelectorAll('.fa-top [data-action="home"]')) el.addEventListener('click', goHome);
  mountTools();
  mountTitlebar();
  mountMenubar();
  mountNative();
  const skip = qs<HTMLAnchorElement>(document, '.fa-skip');
  setText(skip, S.shell.skip);
  skip.addEventListener('click', (ev) => {
    ev.preventDefault();
    document.querySelector<HTMLElement>('.fa-pane[data-active]')?.focus({ preventScroll: true });
  });
  const note = qs(document, '.fa-top-note');
  const name = qs(document, '.fa-top-project');
  let held = false;
  let engine: EngineState = 'wait';
  let wasUp = false;
  let flashed = '';
  let flashTimer = 0;
  const paint = (): void => {
    const text = engine === 'down' ? (wasUp ? S.shell.engineLost : S.shell.engineNotYet) : held ? S.shell.heldElsewhere : flashed;
    setText(note, text);
    if (note.title !== text) note.title = text;
    setAttr(qs(document, '.fa-top-mid'), 'data-note', text ? '' : null);
  };
  flash = (text: string) => {
    flashed = text;
    window.clearTimeout(flashTimer);
    flashTimer = window.setTimeout(() => {
      flashed = '';
      paint();
    }, NOTE_MS);
    paint();
  };
  projects.watch(() => {
    const p = projects.current();
    const text = p ? p.name || p.id : '';
    setText(name, text);
    setAttr(name, 'title', p ? p.path : T.noProject);
    refreshNativeMenus();
  });
  watchHeld((now) => {
    held = now;
    paint();
  });
  watchEngine((s) => {
    if (s.state === engine) return;
    const back = engine === 'down' && s.state === 'up' && wasUp;
    engine = s.state;
    if (s.state === 'up') wasUp = true;
    paint();
    if (back) announce(S.shell.engineBack);
  });
}
