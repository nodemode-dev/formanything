import { qs, setHtml, setText } from './dom';
import { mark } from '../icons';
import { watchHeld } from '../engine';
import { S } from '../strings';

export function mountTopBar(goHome: () => void): void {
  setHtml(qs(document, '.fa-brand-mark'), mark());
  qs(document, '[data-action="home"]').addEventListener('click', goHome);
  const note = qs(document, '.fa-top-note');
  watchHeld((held) => {
    setText(note, held ? S.shell.heldElsewhere : '');
    note.title = held ? S.shell.heldElsewhere : '';
  });
}
