import type { ShellContext } from '../../shell';

export function whenSeen(box: HTMLElement, ctx: ShellContext, act: () => void): () => void {
  let seen = false;
  let up = false;
  const go = () => {
    if (seen && up) {
      act();
      seen = false;
      watcher.disconnect();
    }
  };
  const watcher = new IntersectionObserver((entries) => {
    if (entries.some((e) => e.isIntersecting)) {
      seen = true;
      go();
    }
  });
  watcher.observe(box);
  const offEngine = ctx.engine.watch((s) => {
    up = s.state === 'up';
    go();
  });
  return () => {
    watcher.disconnect();
    offEngine();
  };
}
