export type PaneArgs = Record<string, unknown>;

type Handler = (args: PaneArgs) => void;

const handlers = new Map<string, Set<Handler>>();

export function onOpen(id: string, cb: Handler): () => void {
  let set = handlers.get(id);
  if (!set) {
    set = new Set();
    handlers.set(id, set);
  }
  set.add(cb);
  return () => set.delete(cb);
}

export function emitOpen(id: string, args: PaneArgs): void {
  for (const cb of handlers.get(id) ?? []) {
    try {
      cb(args);
    } catch (err) {
      console.error(err);
    }
  }
}
