import { S } from '../strings';
import { paneGroup } from './sidebar';
import { chooseFolder, inDesktop } from './folder';
import type { Command, Keys } from './commands';
import type { PaneDef, PaneGroup, ShellContext } from './types';

const SIDEBAR: PaneGroup[] = ['studio', 'steps', 'foot'];
const DIGITS = ['1', '2', '3', '4', '5', '6', '7', '8', '9'];
const OWN_KEYS: Record<string, Keys> = { prefs: { mod: true, code: 'Comma', label: ',' } };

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
