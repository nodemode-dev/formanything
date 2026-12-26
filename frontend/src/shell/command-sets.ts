import { S } from '../strings';
import { paneGroup } from './sidebar';
import { chooseFolder, inDesktop } from './folder';
import { onAndroid } from './android';
import { saveProjectCopy } from './save-copy';
import { themeMode, toggleTheme } from './theme';
import { zoomIn, zoomOut, zoomReset } from './ui-scale';
import { hashPane } from './panes';
import { checkEngine } from '../engine';
import { DOCK_RIGHT_MIN } from '../dock-adapter';
import { announce } from './announce';
import { errorText } from './format';
import { guide, handStage, signedIn, watchGuide } from '../guide/store';
import { G } from '../guide/strings';
import { focusMenubar } from './menubar';
import { sideHidden, toggleSide } from './side-panel';
import { wantsNativeMenus, refreshNativeMenus } from './native-menu';
import { RECENT_SLOTS } from './menus';
import { flashNote } from './topbar';
import { canUseWindow, minimizeWindow, toggleMaximizeWindow } from './titlebar';
import type { Project } from './projects';

const slug = (text: string): string => text.toLowerCase().trim().replace(/[^\p{L}\p{N}\s_-]/gu, '').replace(/\s/g, '-');
import type { Command, Keys } from './commands';
import { DOCK_CHORD } from './commands';
import type { InstallKind, PaneDef, PaneGroup, ShellContext } from './types';

const SIDEBAR: PaneGroup[] = ['studio', 'steps', 'foot'];
const DIGITS = ['1', '2', '3', '4', '5', '6', '7', '8', '9'];
const INSTALLS: Array<[InstallKind, string]> = [['claude', 'Claude Code'], ['codex', 'Codex'], ['opencode', 'OpenCode'], ['grok', 'Grok Build'], ['cursor', 'Cursor'], ['antigravity', 'Antigravity'], ['ollama', 'Ollama']];
const OWN_KEYS: Record<string, Keys> = { prefs: { mod: true, code: 'Comma', label: ',' }, idea: { alt: true, code: 'Digit0', label: '0' } };

function focusLater(sel: string): void {
  requestAnimationFrame(() => document.querySelector<HTMLElement>(sel)?.focus());
}

export function projectCommands(ctx: ShellContext): Command[] {
  const C = S.commands;
  const needProject = () => (ctx.projects.current() ? '' : C.noProject);
  return [
    {
      id: 'project.new',
      group: 'project',
      icon: 'new',
      title: () => C.newApp,
      detail: () => C.newAppDetail,
      keys: { alt: true, shift: true, code: 'KeyN', label: 'N' },
      run: () => ctx.openPane('new', { from: 'command' }),
    },
    {
      id: 'project.open',
      group: 'project',
      icon: 'folder-open',
      title: () => C.openFolder,
      detail: () => C.openFolderDetail,
      keys: { alt: true, shift: true, code: 'KeyO', label: 'O' },
      hidden: onAndroid,
      run: () => {
        if (!inDesktop()) {
          ctx.openPane('home');
          focusLater('#home-path');
          return;
        }
        void chooseFolder(C.openFolder).then(async (choice) => {
          if (choice.kind === 'unavailable') {
            ctx.openPane('home');
            focusLater('#home-path');
          }
          if (choice.kind !== 'chosen') return;
          try {
            await ctx.projects.open(choice.path);
            ctx.openPane('project');
          } catch {
            ctx.openPane('home');
          }
        });
      },
    },
    {
      id: 'project.saveCopy',
      group: 'project',
      icon: 'download',
      title: () => C.saveCopy,
      detail: () => C.saveCopyDetail,
      hidden: () => !onAndroid(),
      blocked: needProject,
      run: () => {
        const p = ctx.projects.current();
        if (p) void saveProjectCopy(p);
      },
    },
    {
      id: 'project.check',
      group: 'project',
      icon: 'shield',
      title: () => C.runCheck,
      detail: () => C.runCheckDetail,
      keys: { alt: true, shift: true, code: 'KeyC', label: 'C' },
      blocked: needProject,
      run: () => {
        const id = ctx.projects.current()?.id;
        if (!id) return;
        ctx.openPane('check');
        void ctx.checks.run(id);
      },
    },
    {
      id: 'agents.claude',
      group: 'agents',
      icon: 'terminal',
      title: () => C.claude,
      detail: () => C.claudeDetail,
      blocked: needProject,
      run: () => void ctx.dock.claude(),
    },
    ...recentCommands(ctx),
    ...briefCommands(ctx, needProject),
    ...buildCommands(ctx, needProject),
  ];
}

const MC = {
  recent: (name: string) => `Open ${name} again`,
  missing: 'Its folder is not where it was',
  stepBrief: "Open the open project's brief",
  stepBriefDetail: 'Ideas, at the brief this project was made from',
  close: 'Close the open project',
  closeDetail: 'Its files stay; open it again from Home or File, Open Recent',
  bottomShow: 'Show the bottom panel',
  bottomHide: 'Fold the bottom panel',
  bottomDetail: 'Problems, Build Log and Activity under a project step',
  noBottom: 'The bottom panel is under a project step',
  hasBrief: 'This project already has a brief',
  writeBrief: 'Write a brief for the open project',
  writeBriefDetail: 'Ideas, where an agent or you write it down',
  review: (n: number) => `Hand the review of round ${n} to the agent`,
  reviewAny: 'Hand the review of the round to the agent',
  reviewDetail: 'The same as the guide does when a round is built',
  notReview: 'The guide offers a review when a round is built',
  step: (title: string) => `Start the build step ${title}`,
  stepDetail: 'Build, the same as Start beside the step',
  all: 'Build every step in order',
  allDetail: 'Build, the same as Build all',
  run: 'Run the app',
  runDetail: 'Build, the same as Start under Run',
  stop: 'Stop what Build is running',
  stopDetail: 'The step that runs and every process it started',
  busy: 'A build step is running',
  idle: 'Nothing is running',
  running: 'The app is running',
  notOffered: 'Not offered for this app',
  keys: 'Show every key',
  keysDetail: 'Docs, at the command palette and keys',
  contract: 'Read the app contract',
  contractDetail: 'Check, with every clause of the contract',
  about: 'About FormAnything',
  aboutDetail: 'Docs, from the start',
  menu: 'Open the menus from the keyboard',
  minimize: 'Minimise the window',
  maximize: 'Maximise or restore the window',
  appOnly: 'Only in the desktop app',
  assistant: 'Ask the assistant',
  assistantDetail: "The agent dock's Assistant tab, with the provider chosen in Preferences, Providers",
  menuNative: 'The menus are in the menu bar at the top of the screen',
};

const KEYS_SECTION = 'the-command-palette-and-keys';

const STEP_TITLES: Record<string, string> = {
  doctor: 'Doctor',
  install: 'Install',
  'install-desktop': 'Desktop Toolchain',
  build: 'Window Build',
  freeze: 'Engine Freeze',
  'cargo-check': 'Cargo Check',
  'desktop-build': 'Desktop Build',
};

function recentList(ctx: ShellContext): Project[] {
  const at = (p: Project) => (typeof p.opened_at === 'number' ? p.opened_at * 1000 : Date.parse(String(p.opened_at ?? '')) || 0);
  return [...ctx.projects.state().list].sort((a, b) => at(b) - at(a)).slice(0, RECENT_SLOTS);
}

function recentCommands(ctx: ShellContext): Command[] {
  return Array.from({ length: RECENT_SLOTS }, (_, i) => ({
    id: `recent.${i + 1}`,
    group: 'project' as const,
    icon: 'folder',
    title: () => MC.recent(recentList(ctx)[i]?.name ?? ''),
    menu: () => recentList(ctx)[i]?.name ?? '',
    detail: () => recentList(ctx)[i]?.path ?? '',
    hidden: () => !recentList(ctx)[i],
    blocked: () => (recentList(ctx)[i]?.exists === false ? MC.missing : ''),
    run: () => {
      const p = recentList(ctx)[i];
      if (!p) return;
      void ctx.projects
        .open(p.path)
        .then(() => ctx.openPane('project'))
        .catch((err: unknown) => {
          flashNote(errorText(err));
          ctx.openPane('home');
        });
    },
  }));
}

function briefCommands(ctx: ShellContext, needProject: () => string): Command[] {
  watchGuide(ctx, refreshNativeMenus);
  const reviewRound = (): number | null => {
    const d = guide.data;
    if (!d || d.id !== ctx.projects.current()?.id || d.next.stage !== 'review' || d.next.action !== 'hand') return null;
    return typeof d.brief?.round === 'number' && d.brief.round >= 1 ? d.brief.round : 0;
  };
  return [
    {
      id: 'project.close',
      group: 'project',
      icon: 'close',
      title: () => MC.close,
      detail: () => MC.closeDetail,
      blocked: needProject,
      run: () => ctx.projects.close(),
    },
    {
      id: 'step.brief',
      group: 'project',
      icon: 'idea',
      title: () => MC.stepBrief,
      detail: () => MC.stepBriefDetail,
      hidden: () => ctx.hasPane('brief'),
      blocked: needProject,
      run: () => {
        const idea = guide.data?.brief?.idea;
        ctx.openPane('idea', idea ? { from: 'command', idea } : { from: 'command' });
      },
    },
    {
      id: 'project.brief',
      group: 'project',
      icon: 'idea',
      title: () => MC.writeBrief,
      menu: () => 'Write the Brief',
      detail: () => MC.writeBriefDetail,
      blocked: () => needProject() || (guide.data?.brief ? MC.hasBrief : ''),
      run: () => ctx.openPane('idea', { from: 'command' }),
    },
    {
      id: 'project.review',
      group: 'project',
      icon: 'review',
      title: () => {
        const n = reviewRound();
        return n ? MC.review(n) : MC.reviewAny;
      },
      menu: () => 'Review',
      detail: () => MC.reviewDetail,
      blocked: () => needProject() || (reviewRound() === null ? MC.notReview : ''),
      run: () => {
        const id = ctx.projects.current()?.id;
        if (!id) return;
        const a = G.programs[guide.agent];
        void signedIn(guide.agent).then((signed) => {
          if (signed === false) {
            ctx.openPane('project');
            return;
          }
          return handStage(ctx, id, { stage: 'review' }).then(
            (ok) => announce(ok ? G.sent(a) : G.notSent(a)),
            (err: unknown) => flashNote(G.textFailed(errorText(err))),
          );
        });
      },
    },
  ];
}

interface StepLite {
  step: string;
  state: string;
  offered: boolean;
  reason: string | null;
  blocked: string | null;
  unready: string | null;
}

function buildCommands(ctx: ShellContext, needProject: () => string): Command[] {
  const rows = new Map<string, StepLite>();
  let shownId = '';
  let token = 0;
  let timer = 0;
  const read = async (): Promise<void> => {
    const p = ctx.projects.current();
    const id = p && p.exists ? p.id : '';
    const mine = ++token;
    if (id !== shownId) rows.clear();
    shownId = id;
    if (!id) return refreshNativeMenus();
    try {
      const got = await ctx.engine.get<{ steps?: StepLite[] }>(`/api/projects/${encodeURIComponent(id)}/build/steps`, 10000);
      if (mine !== token) return;
      rows.clear();
      for (const r of got.steps ?? []) rows.set(r.step, r);
    } catch {
      return;
    }
    refreshNativeMenus();
  };
  const soon = () => {
    window.clearTimeout(timer);
    timer = window.setTimeout(() => void read(), 250);
  };
  ctx.projects.watch((s) => {
    if ((s.currentId || '') !== shownId || !rows.size) soon();
  });
  ctx.live.on('build', (ev) => {
    if (ev.name !== 'build.log') soon();
  });
  ctx.live.on(ctx.live.opened, soon);
  const busy = () => [...rows.values()].some((r) => r.state === 'running' || r.state === 'waiting');
  const stepWhy = (key: string): string => {
    const r = rows.get(key);
    if (!r) return '';
    if (!r.offered) return r.reason || MC.notOffered;
    return r.blocked || r.unready || '';
  };
  const start = (step: string) => {
    const id = ctx.projects.current()?.id;
    if (!id) return;
    ctx.openPane('build');
    ctx.engine.post(`/api/projects/${encodeURIComponent(id)}/build`, { steps: step }, 30000).then(soon, (err: unknown) => flashNote(errorText(err)));
  };
  const steps: Command[] = Object.keys(STEP_TITLES).map((key) => ({
    id: `build.${key}`,
    group: 'project' as const,
    icon: 'build',
    title: () => MC.step(STEP_TITLES[key]),
    menu: () => STEP_TITLES[key],
    detail: () => MC.stepDetail,
    blocked: () => needProject() || (busy() ? MC.busy : stepWhy(key)),
    run: () => start(key),
  }));
  return [
    ...steps,
    {
      id: 'build.all',
      group: 'project',
      icon: 'play',
      title: () => MC.all,
      menu: () => 'Build All',
      detail: () => MC.allDetail,
      blocked: () => needProject() || (busy() ? MC.busy : ''),
      run: () => start('all'),
    },
    {
      id: 'build.run',
      group: 'project',
      icon: 'play',
      title: () => MC.run,
      menu: () => 'Run',
      detail: () => MC.runDetail,
      blocked: () => needProject() || (rows.get('run')?.state === 'running' ? MC.running : busy() ? MC.busy : stepWhy('run')),
      run: () => start('run'),
    },
    {
      id: 'build.stop',
      group: 'project',
      icon: 'stop',
      title: () => MC.stop,
      menu: () => 'Stop',
      detail: () => MC.stopDetail,
      blocked: () => needProject() || (busy() ? '' : MC.idle),
      run: () => {
        const id = ctx.projects.current()?.id;
        if (!id) return;
        ctx.engine.post(`/api/projects/${encodeURIComponent(id)}/build/cancel`).then(soon, (err: unknown) => flashNote(errorText(err)));
      },
    },
  ];
}

function helpCommands(ctx: ShellContext): Command[] {
  return [
    {
      id: 'help.keys',
      group: 'window',
      icon: 'keys',
      title: () => MC.keys,
      menu: () => 'Keys',
      detail: () => MC.keysDetail,
      run: () => ctx.openPane('docs', { section: KEYS_SECTION }),
    },
    {
      id: 'window.bottom',
      group: 'window',
      icon: 'panes',
      title: () => (ctx.workspace.bottom.isOpen() ? MC.bottomHide : MC.bottomShow),
      menu: () => (ctx.workspace.bottom.isOpen() ? 'Fold the Bottom Panel' : 'Show the Bottom Panel'),
      detail: () => MC.bottomDetail,
      blocked: () => (document.querySelector('.fa-main')?.getAttribute('data-frame') === 'project' ? '' : MC.noBottom),
      run: () => ctx.workspace.bottom.toggle(),
    },
    {
      id: 'help.contract',
      group: 'window',
      icon: 'contract',
      title: () => MC.contract,
      menu: () => 'The App Contract',
      detail: () => MC.contractDetail,
      run: () => ctx.openPane('check'),
    },
    {
      id: 'help.about',
      group: 'window',
      icon: 'docs',
      title: () => MC.about,
      detail: () => MC.aboutDetail,
      run: () => ctx.openPane('docs'),
    },
    {
      id: 'window.minimize',
      group: 'window',
      icon: 'minimize',
      title: () => MC.minimize,
      menu: () => 'Minimise',
      blocked: () => (canUseWindow() ? '' : MC.appOnly),
      run: minimizeWindow,
    },
    {
      id: 'window.maximize',
      group: 'window',
      icon: 'maximize',
      title: () => MC.maximize,
      menu: () => 'Maximise or Restore',
      blocked: () => (canUseWindow() ? '' : MC.appOnly),
      run: toggleMaximizeWindow,
    },
    {
      id: 'window.menu',
      group: 'window',
      icon: 'command',
      title: () => MC.menu,
      keys: { code: 'F10', label: 'F10' },
      palette: false,
      blocked: () => (wantsNativeMenus() ? MC.menuNative : ''),
      run: focusMenubar,
    },
  ];
}

export function windowCommands(ctx: ShellContext, defs: PaneDef[], palette: () => void): Command[] {
  const C = S.commands;
  const titleOf = (id: string) => defs.find((d) => d.id === id)?.title ?? '';
  return [
    {
      id: 'window.palette',
      group: 'window',
      icon: 'command',
      title: () => C.palette,
      keys: { mod: true, code: 'KeyK', label: 'K' },
      palette: false,
      run: palette,
    },
    {
      id: 'window.dock',
      group: 'window',
      icon: 'terminal',
      title: () => C.dock,
      detail: () => C.dockDetail,
      keys: DOCK_CHORD,
      owner: 'dock',
      run: () => ctx.dock.toggle(),
    },
    {
      id: 'agents.assistant',
      group: 'agents',
      icon: 'assistant',
      title: () => MC.assistant,
      menu: () => 'Assistant',
      detail: () => MC.assistantDetail,
      run: () => ctx.dock.assistant(),
    },
    ...INSTALLS.map(([kind, name]): Command => ({
      id: `agents.install.${kind}`,
      group: 'agents',
      icon: 'download',
      title: () => C.install(name),
      detail: () => C.installDetail(name),
      run: () => void ctx.dock.install(kind),
    })),
    {
      id: 'agents.tour',
      group: 'agents',
      icon: 'terminal',
      title: () => C.tour,
      menu: () => 'Show Agent Dock Tour Again',
      run: () => {
        if (ctx.dock.tour()) return;
        ctx.dock.open();
      },
    },
    {
      id: 'window.side',
      group: 'window',
      icon: 'panes',
      title: () => (sideHidden() ? C.sideShow : C.sideHide),
      menu: () => (sideHidden() ? 'Show the Side Panel' : 'Hide the Side Panel'),
      keys: { alt: true, shift: true, code: 'KeyB', label: 'B' },
      run: toggleSide,
    },
    {
      id: 'window.dockSide',
      group: 'window',
      icon: 'dock-right',
      title: () => (ctx.dock.side() === 'right' ? C.dockBottom : C.dockRight),
      menu: () => (ctx.dock.side() === 'right' ? 'Move the Dock to the Bottom' : 'Move the Dock to the Right'),
      keys: { alt: true, shift: true, code: 'KeyD', label: 'D' },
      blocked: () => (ctx.dock.side() === 'bottom' && !ctx.dock.canRight() ? C.dockNarrow(DOCK_RIGHT_MIN) : ''),
      run: () => {
        ctx.dock.setSide(ctx.dock.side() === 'right' ? 'bottom' : 'right');
        if (!ctx.dock.isOpen()) ctx.dock.open();
      },
    },
    {
      id: 'window.theme',
      group: 'window',
      icon: 'sun',
      title: () => (themeMode() === 'dark' ? C.toLight : C.toDark),
      menu: () => (themeMode() === 'dark' ? 'Switch to Light Theme' : 'Switch to Dark Theme'),
      keys: { alt: true, shift: true, code: 'KeyT', label: 'T' },
      run: toggleTheme,
    },
    {
      id: 'window.zoomIn',
      group: 'window',
      icon: 'zoom-in',
      title: () => C.zoomIn,
      detail: () => C.zoomDetail,
      menu: () => 'Zoom In',
      keys: { mod: true, code: 'Equal', label: '=' },
      run: () => void zoomIn(),
    },
    {
      id: 'window.zoomOut',
      group: 'window',
      icon: 'zoom-out',
      title: () => C.zoomOut,
      detail: () => C.zoomDetail,
      menu: () => 'Zoom Out',
      keys: { mod: true, code: 'Minus', label: '-' },
      run: () => void zoomOut(),
    },
    {
      id: 'window.actualSize',
      group: 'window',
      icon: 'zoom-fit',
      title: () => C.actualSize,
      menu: () => 'Actual Size',
      keys: { mod: true, code: 'Digit0', label: '0' },
      run: () => void zoomReset(),
    },
    {
      id: 'window.help',
      group: 'window',
      icon: 'docs',
      title: () => C.help,
      detail: () => C.helpDetail,
      keys: { alt: true, shift: true, code: 'KeyH', label: 'H' },
      run: () => {
        const here = hashPane();
        ctx.openPane('docs', here && here !== 'docs' ? { section: slug(titleOf(here)) } : undefined);
      },
    },
    {
      id: 'window.engine',
      group: 'window',
      icon: 'engine',
      title: () => C.engine,
      detail: () => C.engineDetail,
      run: () => void checkEngine(),
    },
    ...helpCommands(ctx),
  ];
}

export function sidebarOrder(defs: PaneDef[]): PaneDef[] {
  return SIDEBAR.flatMap((g) => defs.filter((d) => paneGroup(d) === g));
}

export function paneCommands(defs: PaneDef[], ctx: ShellContext): Command[] {
  let digit = 0;
  return sidebarOrder(defs).map((def) => {
    const own = OWN_KEYS[def.id];
    const keys: Keys | undefined = own ?? (digit < DIGITS.length ? { alt: true, code: `Digit${DIGITS[digit]}`, label: DIGITS[digit++] } : undefined);
    return {
      id: `go.${def.id}`,
      group: 'go',
      icon: def.icon,
      title: () => S.commands.go(def.title),
      keys,
      run: () => ctx.openPane(def.id),
    };
  });
}
