import { qs, setText } from './dom';
import { watchEngine, watchHeld } from '../engine';
import type { EngineState } from '../engine';
import { announce } from './announce';
import { S } from '../strings';

export function mountTopBar(goHome: () => void): void {
  qs(document, '[data-action="home"]').addEventListener('click', goHome);
  const skip = qs<HTMLAnchorElement>(document, '.fa-skip');
  setText(skip, S.shell.skip);
  skip.addEventListener('click', (ev) => {
    ev.preventDefault();
    document.querySelector<HTMLElement>('.fa-pane[data-active]')?.focus({ preventScroll: true });
  });
  const note = qs(document, '.fa-top-note');
  let held = false;
  let engine: EngineState = 'wait';
  let wasUp = false;
  const paint = (): void => {
    const text = engine === 'down' ? (wasUp ? S.shell.engineLost : S.shell.engineNotYet) : held ? S.shell.heldElsewhere : '';
    setText(note, text);
    if (note.title !== text) note.title = text;
  };
  watchHeld((now) => {
    held = now;
    paint();
  });
  watchEngine((s) => {
    if (s.state === engine) return;
    const back = engine === 'down' && s.state === 'up' && wasUp;
    engine = s.state;
    if (s.state === 'up') wasUp = true;
    paint();
    if (back) announce(S.shell.engineBack);
  });
}
