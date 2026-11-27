import { engine } from '../engine';

const BEAT_MS = 4000;

let started = false;

function beat(): void {
  void engine.post('/api/window/beat', undefined, BEAT_MS).catch(() => undefined);
}

export function holdWindow(): void {
  if (started) return;
  started = true;
  beat();
  window.setInterval(beat, BEAT_MS);
  document.addEventListener('visibilitychange', () => {
    if (document.visibilityState === 'visible') beat();
  });
}
