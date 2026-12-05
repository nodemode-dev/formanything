import { S } from '../strings';
import { onMac } from './platform';

export type CommandGroup = 'go' | 'project' | 'window' | 'agents';

export interface Keys {
  mod?: boolean;
  alt?: boolean;
  shift?: boolean;
  code: string;
  label: string;
}

export interface Command {
  id: string;
  group: CommandGroup;
  icon: string;
  title(): string;
  menu?(): string;
  detail?(): string;
  keys?: Keys;
  owner?: 'dock';
  palette?: boolean;
  hidden?(): boolean;
  blocked?(): string;
  run(): void;
}

export const GROUPS: CommandGroup[] = ['go', 'project', 'window', 'agents'];

export const DOCK_CHORD: Keys = { mod: true, code: 'KeyJ', label: 'J' };

const catalogue = new Map<string, Command>();

const SYSTEM = new Set(['KeyQ', 'KeyW', 'KeyH', 'KeyM', 'KeyC', 'KeyV', 'KeyX', 'KeyA', 'KeyZ', 'Tab', 'Space', 'Backquote', 'Backspace', 'ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown']);
const PICTURES = new Set(['Digit3', 'Digit4', 'Digit5']);
const EDITING = new Set(['Backspace', 'ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown']);

export function systemKey(k: Keys): boolean {
  if (k.mod) return SYSTEM.has(k.code) || (!!k.shift && PICTURES.has(k.code));
  return !!k.alt && EDITING.has(k.code);
}

export { onMac };

export function register(list: Command[]): void {
  for (const cmd of list) {
    if (catalogue.has(cmd.id)) console.warn(`FormAnything: command ${cmd.id} registered twice`);
    if (cmd.keys && systemKey(cmd.keys)) {
      console.warn(`FormAnything: command ${cmd.id} keeps no key, because ${keyText(cmd.keys)} belongs to the system or to text editing`);
      catalogue.set(cmd.id, { ...cmd, keys: undefined });
      continue;
    }
    catalogue.set(cmd.id, cmd);
  }
}

export function all(): Command[] {
  const list = Array.from(catalogue.values());
  return GROUPS.flatMap((g) => list.filter((c) => c.group === g));
}

export function find(id: string): Command | undefined {
  return catalogue.get(id);
}

export function run(id: string): boolean {
  const cmd = catalogue.get(id);
  if (!cmd || cmd.hidden?.() || cmd.blocked?.()) return false;
  cmd.run();
  return true;
}

export function keyParts(k: Keys): string[] {
  const n = S.keys.names;
  const out: string[] = [];
  if (onMac()) {
    if (k.alt) out.push(n.altMac);
    if (k.shift) out.push(n.shift);
    if (k.mod) out.push(n.modMac);
  } else {
    if (k.mod) out.push(n.mod);
    if (k.alt) out.push(n.alt);
    if (k.shift) out.push(n.shift);
  }
  out.push(k.label);
  return out;
}

export function keyText(k: Keys): string {
  return keyParts(k).join('+');
}

export function matches(k: Keys, e: KeyboardEvent): boolean {
  if (e.code !== k.code) return false;
  const mac = onMac();
  const mod = mac ? e.metaKey : e.ctrlKey;
  const other = mac ? e.ctrlKey : e.metaKey;
  return mod === !!k.mod && e.altKey === !!k.alt && e.shiftKey === !!k.shift && !other;
}

export function byKey(e: KeyboardEvent): Command | undefined {
  for (const cmd of catalogue.values()) if (cmd.keys && matches(cmd.keys, e)) return cmd;
  return undefined;
}

export const commands = { register, all, find, run, byKey, keyParts, keyText, onMac };
export type CommandsApi = typeof commands;
