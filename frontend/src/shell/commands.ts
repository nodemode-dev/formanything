import { S } from '../strings';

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
  detail?(): string;
  keys?: Keys;
  owner?: 'dock';
  palette?: boolean;
  blocked?(): string;
  run(): void;
}

export const GROUPS: CommandGroup[] = ['go', 'project', 'window', 'agents'];

const catalogue = new Map<string, Command>();

export function onMac(): boolean {
  return /Mac|iPhone|iPad/.test(navigator.platform || navigator.userAgent);
}

export function register(list: Command[]): void {
  for (const cmd of list) {
    if (catalogue.has(cmd.id)) console.warn(`FormAnything: command ${cmd.id} registered twice`);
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
  if (!cmd || cmd.blocked?.()) return false;
  cmd.run();
  return true;
}

export function keyParts(k: Keys): string[] {
  const n = S.keys.names;
  const mac = onMac();
  const out: string[] = [];
  if (k.mod) out.push(mac ? n.modMac : n.mod);
  if (k.alt) out.push(mac ? n.altMac : n.alt);
  if (k.shift) out.push(n.shift);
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

export const commands = { register, all, find, run, byKey, keyParts, keyText };
export type CommandsApi = typeof commands;
