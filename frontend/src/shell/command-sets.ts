import { S } from '../strings';
import { paneGroup } from './sidebar';
import type { Command, Keys } from './commands';
import type { PaneDef, PaneGroup, ShellContext } from './types';

const SIDEBAR: PaneGroup[] = ['studio', 'steps', 'foot'];
const DIGITS = ['1', '2', '3', '4', '5', '6', '7', '8', '9'];
const OWN_KEYS: Record<string, Keys> = { prefs: { mod: true, code: 'Comma', label: ',' } };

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
