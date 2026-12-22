import { buildPaneHost, closePopout, discoverPanes, hasPane, hashPane, initialPane, mountAll, onPaneChange, paneIsStep, showPane } from './panes';
import { buildSidebar, markCurrent } from './sidebar';
import { mountSidePanel } from './side-panel';
import { mountTopBar } from './topbar';
import { mountAndroid } from './android';
import { mountThemeSwitch } from './theme';
import { mountStatusBar } from './status';
import { mountDesktopEntry } from './desktop-entry';
import { checkEngine, engine, engineAddress, loadWindowKey, startEngineWatch, watchEngine } from '../engine';
import { VERSION } from '../version';
import type { ShellContext } from './types';
import { emitOpen, onOpen } from './bus';
import type { PaneArgs } from './bus';
import { projects } from './projects';
import { checks } from './checks';
import { live } from './live';
import { settings } from './settings';
import { commands } from './commands';
import { paneCommands, projectCommands, windowCommands } from './command-sets';
import { palette } from '../palette/palette';
import { mountKeys } from './keys';
import { DOCK_RIGHT_MIN, dockChord, isChord as isDockChord, windowDock } from '../dock-adapter';
import { setTourSeen } from '../dock-tour';
import { keepFocus } from './focus';
import { announceChecks } from './announce';
import type { FocusKeeper } from './focus';
import type { WindowDock } from '../dock-adapter';
import type { DockApi } from './types';
import { mountDockItem } from './dockbar';
import { qs } from './dom';
import { CONTRACT_WAIT_MS, loadContract } from './contract';
import { holdWindow } from './hold';
import { mountFollow } from '../follow/follow';
import { mountWorkspace, workspace } from '../workspace';

const REVEAL_WAIT_MS = 600;

let theDock: WindowDock['dock'] | null = null;
let theProgram: WindowDock['program'] | null = null;
let theAssistant: WindowDock['assistant'] | null = null;
let keeper: FocusKeeper | null = null;
const dockWatchers = new Set<() => void>();

const dockApi: DockApi = {
  open: () => {
    keeper?.wantDock();
    theDock?.toggle(true);
  },
  toggle: () => {
    if (!theDock?.isOpen()) keeper?.wantDock();
    theDock?.toggle();
  },
  isOpen: () => theDock?.isOpen() ?? false,
  claude: (prompt) => {
    keeper?.wantDock();
    return theDock ? theDock.claude(prompt) : Promise.resolve(false);
  },
  program: (kind, text) => {
    keeper?.wantDock();
    return theProgram ? theProgram(kind, text) : Promise.resolve(false);
  },
  install: (kind) => {
    keeper?.wantDock();
    if (!theDock) return Promise.resolve(false);
    theDock.toggle(true);
    return theDock.install(kind);
  },
  assistant: () => {
    keeper?.wantDock();
    theAssistant?.();
  },
  tour: () => {
    setTourSeen(false);
    if (!theDock?.isOpen()) return false;
    closePopout();
    setTourSeen(true);
    keeper?.wantDock();
    void theDock.guide();
    return true;
  },
  side: () => theDock?.side() ?? 'bottom',
  storedSide: () => theDock?.storedSide() ?? 'bottom',
  canRight: () => window.innerWidth >= DOCK_RIGHT_MIN,
  setSide: (side) => theDock?.setSide(side),
  chord: dockChord,
  watch: (cb) => {
    dockWatchers.add(cb);
    return () => dockWatchers.delete(cb);
  },
};

export function openPane(id: string, args?: PaneArgs): void {
  const from = document.activeElement;
  if (!showPane(id)) return;
  if (from instanceof HTMLElement && from.closest('.fa-pane:not([data-active])')) {
    document.querySelector<HTMLElement>(`.fa-pane[data-pane="${CSS.escape(id)}"]`)?.focus({ preventScroll: true });
  }
  if (args) emitOpen(id, args);
}

function goHome(): void {
  if (hasPane('home')) openPane('home');
}

const ctx: ShellContext = {
  engine: { get: engine.get, read: engine.read, post: engine.post, del: engine.del, address: engineAddress, watch: watchEngine },
  openPane,
  hasPane,
  onOpen,
  workspace,
  projects,
  checks,
  live,
  settings,
  commands,
  dock: dockApi,
  version: VERSION,
};

function reveal(): void {
  document.body.classList.add('app-ready');
  if ('__TAURI_INTERNALS__' in window) {
    requestAnimationFrame(() => {
      import('@tauri-apps/api/core').then((m) => m.invoke('app_ready')).catch(() => undefined);
    });
  }
}

export function boot(): void {
  const defs = discoverPanes();
  commands.register(paneCommands(defs, ctx));
  commands.register(projectCommands(ctx));
  commands.register(windowCommands(ctx, defs, () => palette.open()));
  buildPaneHost(defs);
  buildSidebar(ctx, openPane);
  mountSidePanel();
  palette.mount();
  mountKeys({ paletteOpen: palette.isOpen, togglePalette: palette.open });
  mountTopBar(goHome);
  mountAndroid((text) => openPane('idea', { words: text }));
  mountThemeSwitch();
  mountStatusBar();
  mountDesktopEntry();
  onPaneChange(markCurrent);
  const follow = mountFollow(ctx);
  commands.register(follow.commands());
  const framed = mountWorkspace(ctx, follow);
  onPaneChange((id) => framed(id, paneIsStep(id)));
  const made = windowDock(ctx);
  theDock = made.dock;
  theProgram = made.program;
  theAssistant = made.assistant;
  const focus = keepFocus({ dockOpen: () => made.dock.isOpen(), isDockChord });
  keeper = focus;
  const paintDock = mountDockItem(dockApi, made.terminals, dockChord());
  let wasOpen = made.dock.isOpen();
  made.dock.onChange = () => {
    const open = made.dock.isOpen();
    if (wasOpen && !open) focus.dockClosed();
    wasOpen = open;
    paintDock();
    made.prime();
    for (const cb of dockWatchers) cb();
  };
  made.dock.onTab = paintDock;
  mountAll(ctx);
  made.dock.mount(qs(document, '.fa-dock-host'));
  paintDock();
  made.prime();
  const first = initialPane(defs);
  if (first) openPane(first);
  window.addEventListener('hashchange', () => {
    const id = hashPane();
    if (id && hasPane(id)) openPane(id);
  });

  void loadWindowKey().then(holdWindow);
  startEngineWatch();
  projects.start();
  checks.start();
  announceChecks(checks, projects);
  live.start();
  settings.start();
  watchEngine((s) => {
    if (s.state === 'up') void loadContract((path) => engine.get<unknown>(path, CONTRACT_WAIT_MS));
  });
  const settled = Promise.all([document.fonts.ready, checkEngine()]);
  const cap = new Promise((done) => window.setTimeout(done, REVEAL_WAIT_MS));
  void Promise.race([settled, cap]).then(() => requestAnimationFrame(reveal));
}
