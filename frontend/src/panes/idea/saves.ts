export interface Saves {
  later(key: string, run: () => Promise<void>): void;
  flush(): Promise<void>;
  busy(): boolean;
}

interface Waiting {
  timer: number;
  run: () => Promise<void>;
}

export function saves(wait: number): Saves {
  const waiting = new Map<string, Waiting>();
  let chain: Promise<void> = Promise.resolve();
  let running = 0;

  function send(key: string): void {
    const held = waiting.get(key);
    if (!held) return;
    window.clearTimeout(held.timer);
    waiting.delete(key);
    running += 1;
    chain = chain.then(held.run).catch((err: unknown) => console.error(err)).finally(() => {
      running -= 1;
    });
  }

  const busy = (): boolean => waiting.size > 0 || running > 0;

  return {
    later(key, run) {
      window.clearTimeout(waiting.get(key)?.timer);
      waiting.set(key, { run, timer: window.setTimeout(() => send(key), wait) });
    },
    async flush() {
      while (busy()) {
        for (const key of Array.from(waiting.keys())) send(key);
        await chain;
      }
    },
    busy,
  };
}
