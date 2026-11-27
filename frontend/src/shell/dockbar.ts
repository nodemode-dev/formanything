import { qs, setAttr, setHtml, setText } from './dom';
import { icon } from '../icons';
import { S } from '../strings';
import type { DockApi } from './types';

export function mountDockItem(dock: DockApi, tabs: () => number, chord: string): () => void {
  const item = qs<HTMLButtonElement>(document, '[data-status="dock"]');
  setHtml(item.querySelector('.glyph'), icon('terminal'));
  item.addEventListener('click', () => dock.toggle());
  return () => {
    const open = dock.isOpen();
    setText(item.querySelector('.label'), S.shell.dock(tabs()));
    setAttr(item, 'aria-pressed', open ? 'true' : 'false');
    setAttr(item, 'title', open ? S.shell.dockOpen(chord) : S.shell.dockClosed(chord));
  };
}
