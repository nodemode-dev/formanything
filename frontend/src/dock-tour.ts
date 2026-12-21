import { storage } from './shell/storage';

export const DOCK_KEY = 'formanything.dock';

const read = (): Record<string, unknown> => {
  try {
    const kept: unknown = JSON.parse(storage.get(DOCK_KEY) ?? 'null');
    return kept && typeof kept === 'object' ? (kept as Record<string, unknown>) : {};
  } catch {
    return {};
  }
};

export function setTourSeen(on: boolean): void {
  const { seen: _seen, ...rest } = read();
  storage.set(DOCK_KEY, JSON.stringify(on ? { ...rest, seen: true } : rest));
}
